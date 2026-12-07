using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Murciélago de las grutas. Tocarlo mata; atravesarlo con el dash lo derrota y RECARGA el dash (estilo Celeste).
    /// Revive cuando el jugador reaparece.
    /// Patrones (<see cref="pattern"/>):
    ///  · Hover: flota en su lugar (un vaivén corto). Es el comportamiento original.
    ///  · Patrol: va y viene entre su posición y <see cref="patrolOffset"/> (o a lo largo de <see cref="pathPoints"/>).
    ///  · Circle: orbita alrededor de su posición (centro) con <see cref="circleRadius"/>.
    ///  · Swoop: cuelga/flota; si el jugador entra en su cono (abajo por defecto) avisa <see cref="telegraphTime"/> s
    ///    y se lanza en línea recta hacia donde estaba el jugador en ese momento; luego regresa a su sitio.
    /// Murciélago de práctica (<see cref="practice"/>): no mata, solo empuja al gato, y revive solo
    /// a los pocos segundos para poder practicar el dash contra él las veces que haga falta (siempre en Hover).
    /// </summary>
    [RequireComponent(typeof(CircleCollider2D))]
    public class CaveBat : MonoBehaviour, ILevelResettable
    {
        public enum BatPattern { Hover, Patrol, Circle, Swoop }
        enum SwoopPhase { Perch, Telegraph, Dive, Pause, Return }

        public SpriteRenderer spriteRenderer;
        [Tooltip("Cuadros de vuelo (N1_Murcielago 0-3).")]
        public Sprite[] flyFrames;
        [Tooltip("Cuadros de golpe y desaparición (N1_Murcielago 7-10).")]
        public Sprite[] defeatFrames;
        [Tooltip("N1_Murcielago_Ataque: 0-1 preparación, 2-3 picada (opcional; si falta se usan los de vuelo).")]
        public Sprite[] attackFrames;
        public float frameDuration = 0.1f;
        public float hoverAmplitude = 0.1f;
        public float hoverSpeed = 2.4f;
        [Tooltip("Brillo que acompaña al murciélago (opcional).")]
        public SpriteRenderer glow;

        [Header("Patrón")]
        public BatPattern pattern = BatPattern.Hover;
        [Tooltip("Reloj de sala: el patrón arranca cuando el jugador entra y se reinicia al reaparecer (vacío = siempre).")]
        public RoomClock clock = new RoomClock();

        [Header("Patrol")]
        [Tooltip("Segundo punto relativo a la posición inicial (si no hay pathPoints).")]
        public Vector2 patrolOffset = new Vector2(4f, 0f);
        [Tooltip("Puntos extra del recorrido en coordenadas de mundo (parte de la posición inicial; va y vuelve).")]
        public Vector2[] pathPoints;
        public float patrolSpeed = 2.5f;
        public float patrolPause = 0.2f;

        [Header("Circle")]
        public float circleRadius = 2f;
        [Tooltip("Velocidad angular en rad/s (negativa = sentido contrario).")]
        public float circleSpeed = 1.4f;
        [Tooltip("Ángulo inicial en grados.")]
        public float circleStartAngle = 0f;

        [Header("Swoop")]
        public float detectRange = 6.5f;
        [Tooltip("Dirección del eje del cono de detección (por defecto, hacia abajo).")]
        public Vector2 coneAxis = Vector2.down;
        public float coneHalfAngle = 50f;
        public float telegraphTime = 0.35f;
        public float diveSpeed = 14f;
        [Tooltip("Cuánto sigue de largo tras llegar al punto objetivo.")]
        public float diveOvershoot = 1f;
        public float returnSpeed = 4f;
        public float pauseAfterDive = 0.3f;
        public float swoopCooldown = 1.2f;

        [Header("Práctica")]
        [Tooltip("Murciélago de práctica: tocarlo sin dash empuja en lugar de matar.")]
        public bool practice;
        [Tooltip("Segundos para que el murciélago de práctica vuelva a aparecer tras derribarlo.")]
        public float practiceRespawn = 1.6f;
        public float bumpSpeed = 7.5f;

        static readonly List<CaveBat> all = new List<CaveBat>();
        /// <summary>Todos los murciélagos activos de la escena.</summary>
        public static IList<CaveBat> All { get { return all; } }
        public bool Alive { get { return alive; } }

        Vector3 home;
        bool alive = true;
        float animTimer;
        int frame;
        float defeatTime;
        float phase;
        CircleCollider2D col;
        Transform playerT;
        float bumpCooldownUntil;
        float flashUntil;

        // Patrol
        Vector3[] route;
        int routeIndex;
        int routeStep = 1;
        float routePause;
        float lastX;
        bool faceRight = true;
        // Swoop
        SwoopPhase swoop = SwoopPhase.Perch;
        float swoopTime;
        Vector3 diveStart;
        Vector3 diveEnd;
        float nextSwoopClock;

        void Awake()
        {
            col = GetComponent<CircleCollider2D>();
            col.isTrigger = true;
            home = transform.position;
            phase = Random.value * 10f;
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
            if (pattern != BatPattern.Hover) HazardUtil.EnsureKinematic(gameObject);
            BuildRoute();
            lastX = home.x;
            if (pattern == BatPattern.Circle) transform.position = CirclePosition(0f);
            if (!practice && pattern != BatPattern.Hover)
                HazardRegistry.Register(this, "bat-pattern", "MURCIÉLAGO VIGILANTE", "PATRULLA, ORBITA O SE LANZA - ESPERA TU MOMENTO O ATRAVIÉSALO CON DASH");
        }

        void OnEnable() { LevelSession.Register(this); all.Add(this); }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            all.Remove(this);
            HazardRegistry.Unregister(this);
        }

        void BuildRoute()
        {
            var pts = new List<Vector3> { home };
            if (pathPoints != null && pathPoints.Length > 0)
                for (int i = 0; i < pathPoints.Length; i++) pts.Add(new Vector3(pathPoints[i].x, pathPoints[i].y, home.z));
            else
                pts.Add(home + new Vector3(patrolOffset.x, patrolOffset.y, 0f));
            route = pts.ToArray();
        }

        Vector3 CirclePosition(float t)
        {
            float a = circleStartAngle * Mathf.Deg2Rad + circleSpeed * t;
            return home + new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0f) * circleRadius;
        }

        void Update()
        {
            float dt = Time.deltaTime;
            animTimer += dt;
            if (alive)
            {
                bool faceMove = false;
                switch (pattern)
                {
                    case BatPattern.Hover:
                        transform.position = home + new Vector3(0f, Mathf.Sin((Time.time + phase) * hoverSpeed) * hoverAmplitude, 0f);
                        break;
                    case BatPattern.Patrol:
                        if (clock.Tick(dt)) UpdatePatrol(dt);
                        faceMove = true;
                        break;
                    case BatPattern.Circle:
                        if (clock.Tick(dt)) transform.position = CirclePosition(clock.Elapsed);
                        faceMove = true;
                        break;
                    case BatPattern.Swoop:
                        if (clock.Tick(dt)) UpdateSwoop(dt);
                        else transform.position = home + new Vector3(0f, Mathf.Sin((Time.time + phase) * hoverSpeed) * hoverAmplitude, 0f);
                        break;
                }

                if (playerT == null && LevelDirector.Instance != null && LevelDirector.Instance.player != null)
                    playerT = LevelDirector.Instance.player.transform;
                if (spriteRenderer != null)
                {
                    if (faceMove)
                    {
                        float dx = transform.position.x - lastX;
                        if (Mathf.Abs(dx) > 0.0005f) faceRight = dx > 0f;
                        spriteRenderer.flipX = !faceRight;
                    }
                    else if (playerT != null)
                    {
                        spriteRenderer.flipX = playerT.position.x < transform.position.x;
                    }
                }
                lastX = transform.position.x;
                AnimateFlight();
                if (spriteRenderer != null)
                {
                    Color baseColor = Color.white;
                    if (pattern == BatPattern.Swoop && swoop == SwoopPhase.Telegraph)
                        baseColor = Mathf.Repeat(Time.time * 22f, 1f) < 0.5f ? new Color(1f, 0.55f, 0.55f, 1f) : Color.white;
                    spriteRenderer.color = Time.time < flashUntil && Mathf.Repeat(Time.time * 20f, 1f) < 0.5f
                        ? new Color(1f, 1f, 1f, 0.35f) : baseColor;
                }
            }
            else if (spriteRenderer != null && spriteRenderer.enabled)
            {
                int i = Mathf.FloorToInt((Time.time - defeatTime) / 0.07f);
                if (defeatFrames == null || i >= defeatFrames.Length) spriteRenderer.enabled = false;
                else spriteRenderer.sprite = defeatFrames[i];
                if (glow != null) glow.enabled = false;
            }
            else if (practice && Time.time - defeatTime >= practiceRespawn)
            {
                ResetForRespawn();
                flashUntil = Time.time + 0.4f;
            }
        }

        void AnimateFlight()
        {
            if (spriteRenderer == null) return;
            bool hasAttack = attackFrames != null && attackFrames.Length >= 4;
            if (pattern == BatPattern.Swoop && hasAttack && (swoop == SwoopPhase.Telegraph || swoop == SwoopPhase.Dive))
            {
                Sprite[] set = swoop == SwoopPhase.Telegraph ? HazardUtil.Range(attackFrames, 0, 2) : HazardUtil.Range(attackFrames, 2, 2);
                Sprite s = HazardUtil.Loop(set, animTimer, swoop == SwoopPhase.Telegraph ? 0.08f : 0.06f);
                if (s != null) spriteRenderer.sprite = s;
                return;
            }
            if (flyFrames != null && flyFrames.Length > 0 && animTimer >= frameDuration)
            {
                animTimer = 0f;
                frame = (frame + 1) % flyFrames.Length;
                spriteRenderer.sprite = flyFrames[frame];
            }
        }

        // ---------------------------------------------------------------- patrulla

        void UpdatePatrol(float dt)
        {
            if (route == null || route.Length < 2) return;
            if (routePause > 0f) { routePause -= dt; return; }
            int target = Mathf.Clamp(routeIndex + routeStep, 0, route.Length - 1);
            Vector3 pos = Vector3.MoveTowards(transform.position, route[target], patrolSpeed * dt);
            transform.position = pos;
            if ((pos - route[target]).sqrMagnitude < 0.0004f)
            {
                routeIndex = target;
                if (routeIndex == route.Length - 1) routeStep = -1;
                else if (routeIndex == 0) routeStep = 1;
                routePause = patrolPause;
            }
        }

        // ---------------------------------------------------------------- picada

        void UpdateSwoop(float dt)
        {
            swoopTime += dt;
            Vector3 pos = transform.position;
            switch (swoop)
            {
                case SwoopPhase.Perch:
                    transform.position = home + new Vector3(0f, Mathf.Sin((Time.time + phase) * hoverSpeed) * hoverAmplitude, 0f);
                    if (clock.Elapsed >= nextSwoopClock && PlayerInCone()) SetSwoop(SwoopPhase.Telegraph);
                    break;
                case SwoopPhase.Telegraph:
                {
                    // Se agazapa y tiembla; al terminar fija el objetivo: donde está el jugador en ese momento.
                    transform.position = home + new Vector3(Random.Range(-0.04f, 0.04f), 0.05f, 0f);
                    if (swoopTime >= telegraphTime)
                    {
                        Vector2 target;
                        if (!HazardUtil.TryPlayerPosition(out target)) target = (Vector2)home + coneAxis.normalized * detectRange * 0.5f;
                        diveStart = transform.position;
                        Vector3 dir = ((Vector3)target - diveStart);
                        dir.z = 0f;
                        dir = dir.sqrMagnitude < 0.01f ? (Vector3)coneAxis.normalized : dir.normalized;
                        diveEnd = (Vector3)target + dir * diveOvershoot;
                        diveEnd.z = home.z;
                        SetSwoop(SwoopPhase.Dive);
                    }
                    break;
                }
                case SwoopPhase.Dive:
                {
                    Vector3 delta = diveEnd - pos;
                    float step = diveSpeed * dt;
                    Vector2 dir2 = delta.sqrMagnitude > 0.0001f ? (Vector2)delta.normalized : Vector2.down;
                    RaycastHit2D wall = Physics2D.Raycast(pos, dir2, step + 0.35f, HazardUtil.SolidMask);
                    if (wall.collider != null || delta.magnitude <= step)
                    {
                        transform.position = wall.collider != null ? (Vector3)(wall.point - dir2 * 0.3f) : diveEnd;
                        SetSwoop(SwoopPhase.Pause);
                    }
                    else transform.position = pos + (Vector3)(dir2 * step);
                    break;
                }
                case SwoopPhase.Pause:
                    if (swoopTime >= pauseAfterDive) SetSwoop(SwoopPhase.Return);
                    break;
                case SwoopPhase.Return:
                    transform.position = Vector3.MoveTowards(pos, home, returnSpeed * dt);
                    if ((transform.position - home).sqrMagnitude < 0.0004f)
                    {
                        nextSwoopClock = clock.Elapsed + swoopCooldown;
                        SetSwoop(SwoopPhase.Perch);
                    }
                    break;
            }
        }

        void SetSwoop(SwoopPhase next)
        {
            swoop = next;
            swoopTime = 0f;
            if (next == SwoopPhase.Telegraph) HazardUtil.Shake(0.02f, 0.15f);
        }

        bool PlayerInCone()
        {
            Vector2 p;
            if (!HazardUtil.TryPlayerPosition(out p)) return false;
            Vector2 from = home;
            Vector2 to = p - from;
            float dist = to.magnitude;
            if (dist > detectRange || dist < 0.5f) return false;
            if (Vector2.Angle(coneAxis, to) > coneHalfAngle) return false;
            return !Physics2D.Linecast(from, p, HazardUtil.SolidMask);
        }

        // ---------------------------------------------------------------- contacto

        void OnTriggerEnter2D(Collider2D other) { Touch(other); }
        void OnTriggerStay2D(Collider2D other) { Touch(other); }

        void Touch(Collider2D other)
        {
            if (!alive) return;
            Rigidbody2D body = other.attachedRigidbody;
            if (body == null) return;
            PlayerDeathHandler player = body.GetComponent<PlayerDeathHandler>();
            if (player == null || player.IsDead) return;
            PlayerDash dash = body.GetComponent<PlayerDash>();
            if (dash != null && dash.IsDashing)
            {
                Defeat();
                dash.RechargeDash(true);
                if (LevelDirector.Instance != null) LevelDirector.Instance.OnEnemyDefeated(transform.position);
            }
            else if (practice)
            {
                Bump(body);
            }
            else
            {
                player.Die();
            }
        }

        void Bump(Rigidbody2D body)
        {
            if (Time.time < bumpCooldownUntil) return;
            bumpCooldownUntil = Time.time + 0.35f;
            GameAudio.Play("bat_bump");
            flashUntil = Time.time + 0.35f;
            Vector2 away = (Vector2)body.position - (Vector2)transform.position;
            float side = Mathf.Abs(away.x) < 0.05f ? 1f : Mathf.Sign(away.x);
            float up = away.y < -0.2f ? -2f : bumpSpeed;
            body.linearVelocity = new Vector2(side * bumpSpeed, up);
            PlayerMovement movement = body.GetComponent<PlayerMovement>();
            if (movement != null) movement.IsJumpRising = false;
            if (LevelDirector.Instance != null) LevelDirector.Instance.OnPracticeBatBump();
        }

        void Defeat()
        {
            alive = false;
            col.enabled = false;
            defeatTime = Time.time;
            GameAudio.PlayAt("bat_defeat", transform.position);
        }

        public void ResetForRespawn()
        {
            alive = true;
            col.enabled = true;
            transform.position = pattern == BatPattern.Circle ? CirclePosition(0f) : home;
            clock.Reset();
            routeIndex = 0;
            routeStep = 1;
            routePause = 0f;
            swoop = SwoopPhase.Perch;
            swoopTime = 0f;
            nextSwoopClock = 0f;
            lastX = transform.position.x;
            if (spriteRenderer != null)
            {
                spriteRenderer.enabled = true;
                if (flyFrames != null && flyFrames.Length > 0) spriteRenderer.sprite = flyFrames[0];
            }
            if (glow != null) glow.enabled = true;
            if (spriteRenderer != null) spriteRenderer.color = Color.white;
        }
    }
}
