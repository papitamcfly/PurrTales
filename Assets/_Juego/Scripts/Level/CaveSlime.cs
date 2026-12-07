using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Baba de las grutas. Caerle encima te hace rebotar y RECARGA el dash (la baba se aplasta);
    /// atravesarla con el dash también la revienta y recarga. Tocarla de lado mata. Revive al reaparecer.
    /// El pivote del objeto es la base de la baba (sobre el piso).
    /// Patrones (<see cref="pattern"/>):
    ///  · Idle: quieta (comportamiento original).
    ///  · Patrol: camina de borde a borde y da la vuelta en paredes y en el borde del piso.
    ///  · Hopper: cada <see cref="hopInterval"/> s se agazapa (aviso) y salta hacia el jugador, sin alejarse más de <see cref="leash"/>.
    ///  · Spitter: quieta; cada <see cref="spitInterval"/> s avisa y escupe una <see cref="SlimeProjectile"/> en arco hacia el jugador.
    /// </summary>
    [RequireComponent(typeof(BoxCollider2D))]
    public class CaveSlime : MonoBehaviour, ILevelResettable
    {
        public enum SlimePattern { Idle, Patrol, Hopper, Spitter }
        enum HopPhase { Rest, Crouch, Air }

        public SpriteRenderer spriteRenderer;
        [Tooltip("Cuadros en reposo (N1_Slime 0-1, 3-4...).")]
        public Sprite[] idleFrames;
        [Tooltip("Cuadros de aplastado / desaparición (N1_Slime 7-10).")]
        public Sprite[] squashFrames;
        public float frameDuration = 0.16f;
        public float bounceSpeed = 11f;
        [Tooltip("Margen para considerar que el jugador viene desde arriba.")]
        public float topTolerance = 0.35f;

        [Header("Patrón")]
        public SlimePattern pattern = SlimePattern.Idle;
        [Tooltip("Reloj de sala: el patrón arranca cuando el jugador entra y se reinicia al reaparecer (vacío = siempre).")]
        public RoomClock clock = new RoomClock();
        [Tooltip("Distancia máxima desde el punto inicial (Patrol / Hopper). 0 = sin límite.")]
        public float leash = 0f;

        [Header("Patrol")]
        public float patrolSpeed = 1.2f;
        public int startDirection = 1;
        public float turnPause = 0.25f;

        [Header("Hopper")]
        public float hopInterval = 1.8f;
        public float hopTelegraph = 0.3f;
        public Vector2 hopVelocity = new Vector2(4.5f, 8f);
        public float hopGravity = 28f;
        public float hopRange = 8f;

        [Header("Spitter")]
        public float spitInterval = 2.6f;
        public float spitTelegraph = 0.45f;
        public float spitRange = 11f;
        [Tooltip("Velocidad horizontal aproximada del proyectil.")]
        public float projectileSpeed = 7f;
        public float projectileGravity = 16f;
        public Vector2 mouthOffset = new Vector2(0f, 0.55f);
        [Tooltip("N1_Proyectil_Baba (8x8): 0-3 gota, 4-6 salpicadura.")]
        public Sprite[] projectileFrames;
        [Tooltip("Retraso inicial del ritmo de disparo.")]
        public float startOffset = 0f;

        static readonly List<CaveSlime> all = new List<CaveSlime>();
        /// <summary>Todas las babas activas de la escena.</summary>
        public static IList<CaveSlime> All { get { return all; } }

        bool alive = true;
        float animTimer;
        int frame;
        float squashTime;
        BoxCollider2D col;
        Vector3 home;
        Vector3 spriteHome;
        Vector3 spriteScale = Vector3.one;

        // Patrol
        int dir = 1;
        float pauseTimer;
        // Hopper
        HopPhase hop = HopPhase.Rest;
        float hopTimer;
        Vector2 hopVel;
        // Spitter
        float nextSpit;
        float telegraphLeft = -1f;

        void Awake()
        {
            col = GetComponent<BoxCollider2D>();
            col.isTrigger = true;
            home = transform.position;
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
            if (spriteRenderer != null)
            {
                spriteHome = spriteRenderer.transform.localPosition;
                spriteScale = spriteRenderer.transform.localScale;
            }
            dir = startDirection >= 0 ? 1 : -1;
            nextSpit = spitInterval + startOffset;
            if (pattern != SlimePattern.Idle) HazardUtil.EnsureKinematic(gameObject);
            if (pattern == SlimePattern.Spitter)
                HazardRegistry.Register(this, "slime-spit", "BABA ESCUPIDORA", "AVISA ANTES DE ESCUPIR - ESQUIVA LA GOTA O CAE ENCIMA DE ELLA");
            else if (pattern != SlimePattern.Idle)
                HazardRegistry.Register(this, "slime-move", "BABA MÓVIL", "CAE ENCIMA PARA REBOTAR - DE LADO MATA");
        }

        void OnEnable() { LevelSession.Register(this); all.Add(this); }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            all.Remove(this);
            HazardRegistry.Unregister(this);
        }

        void Update()
        {
            if (spriteRenderer == null) return;
            if (alive)
            {
                animTimer += Time.deltaTime;
                if (idleFrames != null && idleFrames.Length > 0 && animTimer >= frameDuration)
                {
                    animTimer = 0f;
                    frame = (frame + 1) % idleFrames.Length;
                    spriteRenderer.sprite = idleFrames[frame];
                }
                if (pattern != SlimePattern.Idle && clock.Tick(Time.deltaTime))
                {
                    switch (pattern)
                    {
                        case SlimePattern.Patrol: UpdatePatrol(Time.deltaTime); break;
                        case SlimePattern.Hopper: UpdateHopper(Time.deltaTime); break;
                        case SlimePattern.Spitter: UpdateSpitter(Time.deltaTime); break;
                    }
                }
                ApplyPose();
            }
            else if (spriteRenderer.enabled)
            {
                int i = Mathf.FloorToInt((Time.time - squashTime) / 0.08f);
                if (squashFrames == null || i >= squashFrames.Length) spriteRenderer.enabled = false;
                else spriteRenderer.sprite = squashFrames[i];
            }
        }

        // ---------------------------------------------------------------- Patrol

        void UpdatePatrol(float dt)
        {
            if (pauseTimer > 0f) { pauseTimer -= dt; return; }
            Vector3 pos = transform.position;
            int mask = HazardUtil.SolidMask;
            float half = col.size.x * 0.5f;
            bool wall = Physics2D.Raycast(new Vector2(pos.x, pos.y + 0.3f), new Vector2(dir, 0f), half + 0.08f, mask).collider != null;
            bool floorAhead = Physics2D.Raycast(new Vector2(pos.x + dir * (half + 0.05f), pos.y + 0.2f), Vector2.down, 0.7f, mask).collider != null;
            bool beyond = leash > 0f && Mathf.Abs(pos.x - home.x) >= leash && Mathf.Sign(pos.x - home.x) == dir;
            if (wall || !floorAhead || beyond)
            {
                dir = -dir;
                pauseTimer = turnPause;
                return;
            }
            pos.x += dir * patrolSpeed * dt;
            transform.position = pos;
        }

        // ---------------------------------------------------------------- Hopper

        void UpdateHopper(float dt)
        {
            Vector3 pos = transform.position;
            switch (hop)
            {
                case HopPhase.Rest:
                    hopTimer += dt;
                    if (hopTimer >= hopInterval && PlayerWithinRange())
                    {
                        hop = HopPhase.Crouch;
                        hopTimer = 0f;
                    }
                    break;
                case HopPhase.Crouch:
                    hopTimer += dt;
                    if (hopTimer >= hopTelegraph)
                    {
                        Vector2 p;
                        float side = HazardUtil.TryPlayerPosition(out p) ? Mathf.Sign(p.x - pos.x) : dir;
                        if (side == 0f) side = dir;
                        if (leash > 0f && Mathf.Abs(pos.x - home.x) >= leash && Mathf.Sign(pos.x - home.x) == side) side = -side;
                        dir = (int)side;
                        hopVel = new Vector2(side * hopVelocity.x, hopVelocity.y);
                        hop = HopPhase.Air;
                        hopTimer = 0f;
                    }
                    break;
                case HopPhase.Air:
                {
                    hopVel.y -= hopGravity * dt;
                    Vector3 next = pos + new Vector3(hopVel.x, hopVel.y, 0f) * dt;
                    int mask = HazardUtil.SolidMask;
                    // Pared al saltar: se detiene en horizontal.
                    if (Physics2D.Raycast(new Vector2(pos.x, pos.y + 0.3f), new Vector2(Mathf.Sign(hopVel.x), 0f), col.size.x * 0.5f + 0.1f, mask).collider != null)
                    {
                        hopVel.x = 0f;
                        next.x = pos.x;
                    }
                    if (hopVel.y <= 0f)
                    {
                        RaycastHit2D g = Physics2D.Raycast(new Vector2(next.x, pos.y + 0.4f), Vector2.down, pos.y + 0.4f - next.y + 0.02f, mask);
                        if (g.collider != null)
                        {
                            next.y = g.point.y;
                            hop = HopPhase.Rest;
                            hopTimer = 0f;
                            HazardUtil.Shake(0.015f, 0.06f);
                        }
                    }
                    transform.position = next;
                    if (next.y < home.y - 40f) transform.position = home;
                    break;
                }
            }
        }

        bool PlayerWithinRange()
        {
            Vector2 p;
            if (!HazardUtil.TryPlayerPosition(out p)) return false;
            return Mathf.Abs(p.x - transform.position.x) <= hopRange && Mathf.Abs(p.y - transform.position.y) <= hopRange * 0.6f;
        }

        // ---------------------------------------------------------------- Spitter

        void UpdateSpitter(float dt)
        {
            float t = clock.Elapsed;
            if (telegraphLeft < 0f)
            {
                if (t >= nextSpit - spitTelegraph && PlayerWithinSpitRange()) telegraphLeft = spitTelegraph;
                else if (t >= nextSpit) nextSpit += spitInterval;       // jugador fuera de alcance: salta el turno
                return;
            }
            telegraphLeft -= dt;
            if (telegraphLeft <= 0f)
            {
                telegraphLeft = -1f;
                nextSpit = Mathf.Max(nextSpit, t) + spitInterval;
                Spit();
            }
        }

        bool PlayerWithinSpitRange()
        {
            Vector2 p;
            if (!HazardUtil.TryPlayerPosition(out p)) return false;
            Vector2 from = (Vector2)transform.position + mouthOffset;
            if ((p - from).magnitude > spitRange) return false;
            return true;
        }

        void Spit()
        {
            Vector2 target;
            if (!HazardUtil.TryPlayerPosition(out target)) return;
            Vector2 from = (Vector2)transform.position + mouthOffset;
            Vector2 d = target - from;
            float flight = Mathf.Clamp(Mathf.Abs(d.x) / Mathf.Max(0.5f, projectileSpeed), 0.45f, 1.5f);
            float vx = d.x / flight;
            float vy = (d.y + 0.5f * projectileGravity * flight * flight) / flight;
            Material mat = spriteRenderer != null ? spriteRenderer.sharedMaterial : null;
            int order = spriteRenderer != null ? spriteRenderer.sortingOrder + 1 : 12;
            SlimeProjectile.Spawn(from, new Vector2(vx, vy), projectileFrames, mat, order, projectileGravity);
            GameAudio.PlayAt("slime_spit", from);
            HazardUtil.Shake(0.015f, 0.06f);
        }

        // ---------------------------------------------------------------- pose / avisos

        void ApplyPose()
        {
            Vector3 scale = spriteScale;
            Color color = Color.white;
            Vector3 offset = Vector3.zero;
            if (pattern == SlimePattern.Hopper && hop == HopPhase.Crouch)
            {
                float u = Mathf.Clamp01(hopTimer / Mathf.Max(0.01f, hopTelegraph));
                scale = new Vector3(spriteScale.x * (1f + 0.25f * u), spriteScale.y * (1f - 0.3f * u), spriteScale.z);
                offset = new Vector3(0f, -0.08f * u, 0f);
                color = Mathf.Repeat(Time.time * 16f, 1f) < 0.5f ? new Color(0.8f, 1f, 0.7f, 1f) : Color.white;
            }
            else if (pattern == SlimePattern.Spitter && telegraphLeft >= 0f)
            {
                float u = 1f - Mathf.Clamp01(telegraphLeft / Mathf.Max(0.01f, spitTelegraph));
                scale = new Vector3(spriteScale.x * (1f - 0.1f * u), spriteScale.y * (1f + 0.3f * u), spriteScale.z);
                color = Mathf.Repeat(Time.time * 18f, 1f) < 0.5f ? new Color(0.8f, 1f, 0.7f, 1f) : Color.white;
            }
            else if (pattern == SlimePattern.Hopper && hop == HopPhase.Air)
            {
                scale = new Vector3(spriteScale.x * 0.85f, spriteScale.y * 1.2f, spriteScale.z);
            }
            spriteRenderer.transform.localScale = scale;
            spriteRenderer.transform.localPosition = spriteHome + offset;
            spriteRenderer.color = color;
            if (pattern == SlimePattern.Patrol || pattern == SlimePattern.Hopper) spriteRenderer.flipX = dir < 0;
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
            PlayerMovement movement = body.GetComponent<PlayerMovement>();

            if (dash != null && dash.IsDashing)
            {
                Squash();
                dash.RechargeDash(true);
                if (LevelDirector.Instance != null) LevelDirector.Instance.OnEnemyDefeated(transform.position);
                return;
            }

            if (IsStomp(body, other))
            {
                Squash();
                body.linearVelocity = new Vector2(body.linearVelocity.x, bounceSpeed);
                if (movement != null) movement.IsJumpRising = false;
                if (dash != null) dash.RechargeDash(true);
                if (LevelDirector.Instance != null && LevelDirector.Instance.roomCamera != null)
                    LevelDirector.Instance.roomCamera.Shake(0.06f, 0.08f);
            }
            else
            {
                player.Die();
            }
        }

        /// <summary>
        /// ¿El gato cae encima? Antes solo se comparaba la posición de este cuadro, y a la velocidad de caída
        /// (hasta 24 u/s = 0.48 u por paso de física) los pies ya estaban hundidos más que la tolerancia: el pisotón
        /// contaba como golpe de lado y mataba. Ahora se usa también dónde estaban los pies el paso anterior.
        /// </summary>
        bool IsStomp(Rigidbody2D body, Collider2D other)
        {
            float vy = body.linearVelocity.y;
            float myVy = (pattern == SlimePattern.Hopper && hop == HopPhase.Air) ? hopVel.y : 0f;
            if (vy - myVy > 1.5f) return false;                                   // subiendo contra la baba: es de lado/abajo
            float top = col.bounds.max.y;
            float feet = other.bounds.min.y;
            float prevFeet = feet - (vy - myVy) * Time.fixedDeltaTime;           // pies un paso antes
            if (feet >= top - topTolerance) return true;
            if (prevFeet >= top - topTolerance - 0.05f) return true;
            // el centro del gato por encima de la cima y cayendo: también es pisotón (esquinas)
            return vy <= 0f && other.bounds.center.y >= top && Mathf.Abs(other.bounds.center.x - col.bounds.center.x) <= col.bounds.extents.x + other.bounds.extents.x - 0.05f;
        }

        void Squash()
        {
            alive = false;
            col.enabled = false;
            squashTime = Time.time;
            GameAudio.PlayAt("slime_squash", transform.position);
        }

        public void ResetForRespawn()
        {
            alive = true;
            col.enabled = true;
            transform.position = home;
            clock.Reset();
            dir = startDirection >= 0 ? 1 : -1;
            pauseTimer = 0f;
            hop = HopPhase.Rest;
            hopTimer = 0f;
            nextSpit = spitInterval + startOffset;
            telegraphLeft = -1f;
            if (spriteRenderer != null)
            {
                spriteRenderer.enabled = true;
                spriteRenderer.transform.localScale = spriteScale;
                spriteRenderer.transform.localPosition = spriteHome;
                spriteRenderer.color = Color.white;
                if (idleFrames != null && idleFrames.Length > 0) spriteRenderer.sprite = idleFrames[0];
            }
        }
    }
}
