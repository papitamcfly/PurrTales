using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Jefe Final de Purr-tales (El Villano, Sala 19 - Salón del Trono). Pelea de 3 fases:
    ///  - Siempre tiene un ESCUDO arcano: tocarlo (aunque sea con dash) mata.
    ///  - Lanza hechizos (orbes rastreadores, lluvia de meteoros, abanicos y ráfagas). Los hechizos cruzan los portales:
    ///    el que sale por un portal queda DEVUELTO (dorado), persigue al Villano y le rompe el escudo.
    ///  - Con el escudo roto queda ATURDIDO unos segundos cerca del piso: atravesarlo con dash es un golpe.
    ///  - Fase 1 (2 golpes): se teletransporta entre sus puntos, rastreadores + meteoros.
    ///  - Fase 2 (2 golpes): furioso, más rápido, abanicos de saetas; se activan los orbes oscuros de la arena.
    ///  - Fase 3 (3 golpes): FORMA VERDADERA. Vuela en ocho por la arena, golpea el piso (ondas de choque que hay que
    ///    saltar), ráfagas en círculo y lluvia; su escudo aguanta DOS hechizos devueltos.
    ///  - Si el gato muere, se repite solo la fase en curso. Al caer abre el portón hacia la Sala 20.
    /// </summary>
    [RequireComponent(typeof(CircleCollider2D))]
    public class VillainBoss : MonoBehaviour, ILevelResettable
    {
        enum State { Dormant, Intro, Hover, Cast, Teleport, Slam, Stunned, Hurt, Transform, Defeated }
        enum Attack { Seekers, Meteors, Fan, Burst, Slam }

        [Header("Villano (Villano.png, 21 cuadros 32x32)")]
        public SpriteRenderer spriteRenderer;
        public Sprite[] idleFrames;
        public Sprite[] castFrames;
        public Sprite[] damageFrames;
        public Sprite[] defeatFrames;

        [Header("Forma Verdadera (Villano_Forma_Verdadera.png, 20 cuadros 48x48)")]
        public Sprite[] trueIdleFrames;
        public Sprite[] trueCastFrames;
        public Sprite[] trueHurtFrames;
        public Sprite[] trueStunFrames;
        public Sprite[] trueDefeatFrames;

        [Header("Hechizos (N3_Hechizos_Jefe.png, 16x16) y escudo (N3_Escudo_Jefe.png, 32x32)")]
        public Sprite[] hostileSpellFrames;
        public Sprite[] returnedSpellFrames;
        public Sprite[] meteorFrames;
        public Sprite[] waveFrames;
        public Sprite[] burstFrames;
        public Sprite[] shieldFrames;
        public Sprite[] shieldBreakFrames;
        public Sprite glowSprite;
        public SpriteRenderer glow;
        public SpriteRenderer shieldRenderer;
        [Tooltip("Sellos de vida sobre el Villano (opcionales).")]
        public SpriteRenderer[] sealRenderers;

        [Header("Arena (Sala 19)")]
        [Tooltip("Puntos donde flota y se teletransporta en las fases 1 y 2.")]
        public Vector2[] phasePositions;
        public Rect arenaBounds;
        [Tooltip("Altura del piso de la arena (mundo).")]
        public float floorY;
        [Tooltip("Altura de la bóveda (mundo).")]
        public float ceilingY;
        [Tooltip("La pelea empieza cuando el gato pasa de esta X.")]
        public float startX;
        public BossGate bossGate;
        public DarkOrb[] arenaOrbs;
        public EnergyConduit[] arenaConduits;
        public FloatingSkull[] arenaSkulls;

        [Header("Reglas")]
        public int[] hitsPerPhase = { 2, 2, 3 };
        public int[] shieldPerPhase = { 1, 1, 2 };
        public float[] stunPerPhase = { 3.6f, 3.2f, 2.8f };
        public float villainRadius = 0.95f;
        public float trueRadius = 1.45f;

        static readonly Color Crimson = new Color(1f, 0.28f, 0.45f, 0.34f);
        static readonly Color Enraged = new Color(1f, 0.18f, 0.2f, 0.45f);
        static readonly Color TrueGlow = new Color(0.82f, 0.25f, 1f, 0.5f);
        static readonly Color StunGlow = new Color(1f, 0.9f, 0.45f, 0.4f);
        static readonly Color BarBg = new Color(0.067f, 0.02f, 0.137f, 0.82f);
        static readonly Color BarGold = new Color(1f, 0.945f, 0.659f, 1f);
        static readonly Color PipOn = new Color(0.96f, 0.32f, 0.65f, 1f);
        static readonly Color PipOff = new Color(0.28f, 0.16f, 0.36f, 0.5f);
        static readonly Color ShieldCol = new Color(0.55f, 0.97f, 0.93f, 1f);

        CircleCollider2D col;
        State state = State.Dormant;
        int phase;
        int hitsLeft;
        int shieldLeft;
        float stateTimer;
        float animTimer;
        float phaseTime;
        float attackCooldown;
        float teleportCooldown;
        int attackStep;
        Attack currentAttack;
        int castFired;
        float castNext;
        bool teleportMoved;
        int anchorIndex;
        Vector3 anchorPos;
        Vector3 slamFrom;
        float slamX;
        Vector3 stunFrom;
        Vector3 stunTo;
        float shieldBreakTimer = -1f;
        bool introShown;
        bool firstBreakShown;
        bool hazardsDirty = true;
        float invulnUntil = -99f;
        readonly List<BossSpell> spells = new List<BossSpell>();
        readonly List<BossShockwave> waves = new List<BossShockwave>();

        public bool IsDefeated { get { return state == State.Defeated; } }
        public int Phase { get { return phase; } }
        public bool TrueForm { get { return phase >= 2; } }
        public Vector2 Center { get { return transform.position; } }
        public float FloorY { get { return floorY; } }
        public float HitRadius { get { return TrueForm ? trueRadius : villainRadius; } }
        /// <summary>Los hechizos devueltos solo lo persiguen mientras tiene escudo y está en la arena.</summary>
        public bool CanBeStruckBySpells
        {
            get { return state == State.Hover || state == State.Cast || state == State.Slam || state == State.Teleport; }
        }

        int HitsFor(int p) { return hitsPerPhase != null && p < hitsPerPhase.Length ? Mathf.Max(1, hitsPerPhase[p]) : 2; }
        int ShieldFor(int p) { return shieldPerPhase != null && p < shieldPerPhase.Length ? Mathf.Max(1, shieldPerPhase[p]) : 1; }
        float StunFor(int p) { return stunPerPhase != null && p < stunPerPhase.Length ? stunPerPhase[p] : 3f; }

        void Awake()
        {
            col = GetComponent<CircleCollider2D>();
            col.isTrigger = true;
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
            if (floorY == 0f && ceilingY == 0f && arenaBounds.height > 0f)
            {
                floorY = arenaBounds.yMin + 3f;
                ceilingY = arenaBounds.yMax - 2f;
            }
            if (startX == 0f) startX = arenaBounds.xMin + 7f;
            phase = 0;
            ResetPhase(true);
            state = State.Dormant;
            HazardRegistry.Register(this, "villain-boss", "EL VILLANO", "SUS HECHIZOS CRUZAN TUS PORTALES: HAZ QUE ENTREN EN UNO");
        }

        void OnEnable() { LevelSession.Register(this); }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            HazardRegistry.Unregister(this);
        }

        // ================================================================== ciclo

        void Update()
        {
            float dt = Time.deltaTime;
            animTimer += dt;
            stateTimer += dt;
            if (hazardsDirty) ApplyHazards();

            bool playerHere = HazardUtil.LivePlayer != null && HazardUtil.PlayerInRect(arenaBounds);

            switch (state)
            {
                case State.Dormant:
                    HoverAt(anchorPos, dt, 1f);
                    PlayIdle();
                    Vector2 pp;
                    if (HazardUtil.TryPlayerPosition(out pp) && HazardUtil.PlayerInRect(arenaBounds) && pp.x > startX)
                        StartIntro();
                    break;

                case State.Intro:
                    HoverAt(anchorPos, dt, 1f);
                    PlayCast();
                    if (stateTimer > 1.6f) EnterHover(0.9f);
                    break;

                case State.Hover:
                    phaseTime += dt;
                    Move(dt);
                    PlayIdle();
                    if (!playerHere) break;
                    attackCooldown -= dt;
                    teleportCooldown -= dt;
                    if (!TrueForm && teleportCooldown <= 0f) { BeginTeleport(); break; }
                    if (attackCooldown <= 0f) BeginAttack();
                    break;

                case State.Cast:
                    phaseTime += dt;
                    Move(dt * 0.35f);
                    PlayCast();
                    UpdateCast();
                    break;

                case State.Teleport:
                    UpdateTeleport();
                    break;

                case State.Slam:
                    UpdateSlam(dt);
                    break;

                case State.Stunned:
                    UpdateStun();
                    break;

                case State.Hurt:
                    UpdateHurt();
                    break;

                case State.Transform:
                    UpdateTransform();
                    break;

                case State.Defeated:
                    UpdateDefeat();
                    break;
            }

            UpdateShieldVisual(dt);
            UpdateGlow();
            if (spriteRenderer != null && state != State.Defeated)
            {
                Vector2 p2;
                if (HazardUtil.TryPlayerPosition(out p2)) spriteRenderer.flipX = p2.x > transform.position.x;
            }
        }

        // ================================================================== movimiento

        void HoverAt(Vector3 at, float dt, float amp)
        {
            float bob = Mathf.Sin(Time.time * 2.2f) * 0.18f * amp;
            transform.position = at + new Vector3(0f, bob, 0f);
        }

        void Move(float dt)
        {
            if (TrueForm)
            {
                // ocho amplio por la mitad alta de la arena
                float cx = arenaBounds.center.x;
                float cy = floorY + 10.2f;
                float t = phaseTime;
                float halfW = Mathf.Max(4f, arenaBounds.width * 0.5f - 9f);
                Vector3 target = new Vector3(cx + Mathf.Sin(t * 0.42f) * halfW, cy + Mathf.Sin(t * 0.84f) * 2.2f, 0f);
                transform.position = Vector3.Lerp(transform.position, target, 1f - Mathf.Exp(-4f * Mathf.Max(dt, 0.0001f)));
            }
            else
            {
                anchorPos.x += Mathf.Sin(phaseTime * 0.9f) * 0.6f * dt;
                HoverAt(anchorPos, dt, 1f);
            }
        }

        // ================================================================== estados

        void StartIntro()
        {
            state = State.Intro;
            stateTimer = 0f;
            if (!introShown)
            {
                introShown = true;
                Toast("¡EL VILLANO TE ESPERA!", "ROMPE SU ESCUDO CON SUS PROPIOS HECHIZOS", 4.2f, true);
                HazardUtil.Shake(0.12f, 0.35f);
            }
        }

        void EnterHover(float firstAttackDelay)
        {
            state = State.Hover;
            stateTimer = 0f;
            attackCooldown = firstAttackDelay;
            if (teleportCooldown <= 0f) teleportCooldown = TeleportEvery();
        }

        float TeleportEvery() { return phase == 0 ? 5.5f : 4.2f; }
        float AttackGap() { return phase == 0 ? 1.9f : (phase == 1 ? 1.4f : 1.15f); }

        void BeginAttack()
        {
            Attack[] cycle;
            if (phase == 0) cycle = new[] { Attack.Seekers, Attack.Meteors, Attack.Seekers, Attack.Meteors };
            else if (phase == 1) cycle = new[] { Attack.Seekers, Attack.Fan, Attack.Meteors, Attack.Fan, Attack.Seekers, Attack.Meteors };
            else cycle = new[] { Attack.Burst, Attack.Slam, Attack.Meteors, Attack.Seekers, Attack.Slam, Attack.Burst, Attack.Meteors };
            currentAttack = cycle[attackStep % cycle.Length];
            attackStep++;

            if (currentAttack == Attack.Slam)
            {
                state = State.Slam;
                stateTimer = 0f;
                slamFrom = transform.position;
                // cae cerca del gato, lejos de los fosos y del pilar central
                Vector2 pp;
                float x = HazardUtil.TryPlayerPosition(out pp) ? pp.x : transform.position.x;
                x = Mathf.Clamp(x, arenaBounds.xMin + 9f, arenaBounds.xMax - 9f);
                float cx = arenaBounds.center.x;
                if (Mathf.Abs(x - cx) < 3.5f) x = cx + (x < cx ? -3.5f : 3.5f);
                slamX = x;
                return;
            }
            state = State.Cast;
            stateTimer = 0f;
            castFired = 0;
            castNext = currentAttack == Attack.Meteors ? 0.45f : 0.55f;
        }

        void UpdateCast()
        {
            int total;
            float interval;
            switch (currentAttack)
            {
                case Attack.Seekers: total = phase == 0 ? 2 : 3; interval = 0.45f; break;
                case Attack.Meteors: total = phase == 0 ? 5 : (phase == 1 ? 7 : 8); interval = phase == 0 ? 0.42f : 0.32f; break;
                case Attack.Fan: total = 1; interval = 0f; break;
                default: total = 1; interval = 0f; break;
            }
            while (castFired < total && stateTimer >= castNext)
            {
                Fire(castFired);
                castFired++;
                castNext += interval;
            }
            if (castFired >= total && stateTimer >= castNext + 0.35f)
            {
                state = State.Hover;
                stateTimer = 0f;
                attackCooldown = AttackGap();
            }
        }

        void Fire(int index)
        {
            Vector2 c = Center;
            Vector2 pp;
            bool hasP = HazardUtil.TryPlayerPosition(out pp);
            Vector2 toP = hasP ? (pp - c).normalized : Vector2.down;
            switch (currentAttack)
            {
                case Attack.Seekers:
                {
                    float side = (index % 2 == 0 ? 1f : -1f) * (30f + 10f * (index / 2));
                    Vector2 d = Quaternion.Euler(0f, 0f, side) * toP;
                    AddSpell(BossSpell.Spawn(this, BossSpellKind.Seeker, c + d * HitRadius, d, phase == 0 ? 5.6f : 6.4f, 0f));
                    break;
                }
                case Attack.Meteors:
                {
                    float x = MeteorColumn(index, hasP ? pp.x : c.x);
                    AddSpell(BossSpell.Spawn(this, BossSpellKind.Meteor, new Vector2(x, ceilingY - 0.8f), Vector2.down, 6f, phase == 0 ? 0.85f : 0.7f));
                    break;
                }
                case Attack.Fan:
                {
                    for (int k = -2; k <= 2; k++)
                    {
                        Vector2 d = Quaternion.Euler(0f, 0f, k * 14f) * toP;
                        AddSpell(BossSpell.Spawn(this, BossSpellKind.Bolt, c + d * HitRadius, d, 8.5f, 0f));
                    }
                    break;
                }
                case Attack.Burst:
                {
                    int n = 10;
                    float off = Random.Range(0f, 36f);
                    for (int k = 0; k < n; k++)
                    {
                        Vector2 d = Quaternion.Euler(0f, 0f, off + k * 360f / n) * Vector2.right;
                        AddSpell(BossSpell.Spawn(this, BossSpellKind.Bolt, c + d * HitRadius, d, 6.8f, 0f));
                    }
                    HazardUtil.Shake(0.08f, 0.15f);
                    break;
                }
            }
        }

        /// <summary>Columnas de la lluvia: cerca del gato, al azar y, si hay un portal en el piso, una de cada tres ahí.</summary>
        float MeteorColumn(int index, float playerX)
        {
            float lo = arenaBounds.xMin + 2.5f, hi = arenaBounds.xMax - 2.5f;
            if (index % 3 == 2)
            {
                PortalManager pm = PortalManager.Instance;
                if (pm != null)
                {
                    Portal[] ps = { pm.BluePortal, pm.OrangePortal };
                    for (int i = 0; i < ps.Length; i++)
                    {
                        Portal p = ps[(i + index) % 2];
                        if (p != null && p.IsActive && p.ExitDirection.y > 0.7f && arenaBounds.Contains(p.SurfacePoint))
                            return p.SurfacePoint.x + Random.Range(-0.25f, 0.25f);
                    }
                }
            }
            float x = index % 2 == 0 ? playerX + Random.Range(-2.5f, 2.5f) : Random.Range(lo, hi);
            return Mathf.Clamp(x, lo, hi);
        }

        void AddSpell(BossSpell s)
        {
            if (s != null) spells.Add(s);
        }

        public void ForgetSpell(BossSpell s)
        {
            spells.Remove(s);
        }

        // ------------------------------------------------------------------ teletransporte

        void BeginTeleport()
        {
            state = State.Teleport;
            stateTimer = 0f;
            teleportMoved = false;
        }

        void UpdateTeleport()
        {
            const float dur = 0.7f;
            float half = dur * 0.5f;
            if (!teleportMoved && stateTimer >= half)
            {
                teleportMoved = true;
                PickAnchor();
            }
            HoverAt(anchorPos, Time.deltaTime, 0.5f);
            if (spriteRenderer != null)
            {
                Sprite sp = HazardUtil.Loop(castFrames, stateTimer, 0.07f);
                if (sp != null) spriteRenderer.sprite = sp;
                float a = Mathf.Clamp01(Mathf.Abs(stateTimer - half) / half);
                spriteRenderer.color = new Color(0.88f, 0.68f, 1f, 0.1f + 0.9f * a);
            }
            if (stateTimer >= dur)
            {
                if (spriteRenderer != null) spriteRenderer.color = Color.white;
                teleportCooldown = TeleportEvery();
                state = State.Hover;
                stateTimer = 0f;
                attackCooldown = Mathf.Max(attackCooldown, 0.6f);
            }
        }

        void PickAnchor()
        {
            if (phasePositions == null || phasePositions.Length == 0)
            {
                anchorPos = new Vector3(arenaBounds.center.x, floorY + 8f, 0f);
                return;
            }
            int n = phasePositions.Length;
            Vector2 pp;
            bool hasP = HazardUtil.TryPlayerPosition(out pp);
            int best = anchorIndex;
            float bestScore = -1f;
            for (int k = 0; k < 4; k++)
            {
                int i = Random.Range(0, n);
                if (i == anchorIndex && n > 1) continue;
                float score = hasP ? Vector2.Distance(phasePositions[i], pp) : Random.value;
                if (score > bestScore) { bestScore = score; best = i; }
            }
            if (best == anchorIndex && n > 1) best = (anchorIndex + 1) % n;
            anchorIndex = best;
            anchorPos = new Vector3(phasePositions[best].x, phasePositions[best].y, 0f);
        }

        // ------------------------------------------------------------------ golpe al piso (forma verdadera)

        void UpdateSlam(float dt)
        {
            float landY = floorY + trueRadius + 0.15f;
            Sprite sp = null;
            if (stateTimer < 0.45f)
            {
                // se eleva y avisa
                float k = Mathf.SmoothStep(0f, 1f, stateTimer / 0.45f);
                transform.position = new Vector3(Mathf.Lerp(slamFrom.x, slamX, k) + Random.Range(-0.05f, 0.05f), slamFrom.y + stateTimer * 1.6f, 0f);
                sp = HazardUtil.Loop(trueCastFrames, stateTimer, 0.08f);
            }
            else if (transform.position.y > landY + 0.01f && stateTimer < 1.6f)
            {
                Vector3 p = transform.position;
                p.y = Mathf.MoveTowards(p.y, landY, 24f * dt);
                transform.position = p;
                sp = HazardUtil.Loop(trueIdleFrames, stateTimer, 0.08f);
                if (p.y <= landY + 0.01f)
                {
                    HazardUtil.Shake(0.3f, 0.3f);
                    Vector2 fp = new Vector2(p.x, floorY);
                    waves.Add(BossShockwave.Spawn(this, fp + new Vector2(-1.2f, 0f), -1f, 9.5f));
                    waves.Add(BossShockwave.Spawn(this, fp + new Vector2(1.2f, 0f), 1f, 9.5f));
                    slamFrom = p;
                    stateTimer = 1.6f;
                }
            }
            else
            {
                // queda pegado al piso un momento y vuelve a subir
                float u = stateTimer < 2.0f ? 0f : Mathf.Clamp01((stateTimer - 2.0f) / 0.8f);
                Vector3 up = new Vector3(slamFrom.x, floorY + 10.2f, 0f);
                transform.position = Vector3.Lerp(slamFrom, up, Mathf.SmoothStep(0f, 1f, u));
                sp = HazardUtil.Loop(trueIdleFrames, stateTimer, 0.1f);
                if (u >= 1f)
                {
                    state = State.Hover;
                    stateTimer = 0f;
                    attackCooldown = AttackGap();
                    // retoma el ocho desde donde quedó
                    phaseTime = Mathf.Asin(Mathf.Clamp((transform.position.x - arenaBounds.center.x) / Mathf.Max(4f, arenaBounds.width * 0.5f - 9f), -1f, 1f)) / 0.42f;
                }
            }
            if (sp != null && spriteRenderer != null) spriteRenderer.sprite = sp;
        }

        // ------------------------------------------------------------------ escudo, aturdido y golpes

        /// <summary>Lo avisa un hechizo al salir por un portal.</summary>
        public void OnSpellReturned(BossSpell s)
        {
            if (!firstBreakShown && hitsLeft == HitsFor(0) && phase == 0)
                Toast("¡DEVUELTO!", "AHORA EL HECHIZO VA POR ÉL", 1.6f, true);
        }

        /// <summary>Un hechizo devuelto lo alcanza: le quita escudo. True si el hechizo se consumió.</summary>
        public bool TryStrikeWithSpell(BossSpell s, Vector2 pos, float radius)
        {
            if (!CanBeStruckBySpells) return false;
            float r = HitRadius + radius;
            if ((pos - Center).sqrMagnitude > r * r) return false;
            shieldLeft = Mathf.Max(0, shieldLeft - 1);
            shieldBreakTimer = 0f;
            HazardUtil.Shake(0.16f, 0.2f);
            if (shieldLeft <= 0) BeginStun();
            else Toast("¡ESCUDO DAÑADO!", "UN HECHIZO MÁS", 1.6f, true);
            return true;
        }

        void BeginStun()
        {
            state = State.Stunned;
            stateTimer = 0f;
            ClearHostileSpells();
            stunFrom = transform.position;
            float x = Mathf.Clamp(transform.position.x, arenaBounds.xMin + 8.5f, arenaBounds.xMax - 8.5f);
            stunTo = new Vector3(x, floorY + (TrueForm ? 3.4f : 3.1f), 0f);
            if (!firstBreakShown)
            {
                firstBreakShown = true;
                Toast("¡ESCUDO ROTO!", "ESTÁ ATURDIDO: ATRAVIÉSALO CON DASH", 3f, true);
            }
            else Toast("¡ATURDIDO!", "¡DASH!", 1.4f, true);
        }

        void UpdateStun()
        {
            float stun = StunFor(phase);
            float u = Mathf.Clamp01(stateTimer / 0.55f);
            Vector3 p = Vector3.Lerp(stunFrom, stunTo, Mathf.SmoothStep(0f, 1f, u));
            p.y += Mathf.Sin(stateTimer * 3f) * 0.12f;
            transform.position = p;
            if (spriteRenderer != null)
            {
                Sprite sp = TrueForm ? HazardUtil.Loop(trueStunFrames, stateTimer, 0.12f) : HazardUtil.Loop(damageFrames, stateTimer, 0.16f);
                if (sp != null) spriteRenderer.sprite = sp;
                bool blink = stateTimer > stun - 0.8f && Mathf.Repeat(stateTimer * 10f, 1f) < 0.5f;
                spriteRenderer.color = blink ? new Color(1f, 1f, 1f, 0.6f) : new Color(0.85f, 0.85f, 1f, 1f);
            }
            if (stateTimer >= stun)
            {
                // se recupera: vuelve a subir con el escudo entero
                if (spriteRenderer != null) spriteRenderer.color = Color.white;
                shieldLeft = ShieldFor(phase);
                shieldBreakTimer = -1f;
                if (TrueForm) { state = State.Hover; stateTimer = 0f; attackCooldown = 0.8f; }
                else BeginTeleport();
            }
        }

        void OnTriggerEnter2D(Collider2D other) { Touch(other); }
        void OnTriggerStay2D(Collider2D other) { Touch(other); }

        void Touch(Collider2D other)
        {
            if (state == State.Defeated || state == State.Dormant || state == State.Transform || state == State.Hurt) return;
            if (state == State.Teleport && stateTimer > 0.2f && stateTimer < 0.5f) return; // a medio teletransporte no está
            PlayerDeathHandler p = HazardUtil.FromCollider(other);
            if (p == null) return;

            if (state == State.Stunned)
            {
                if (HazardUtil.IsDashing(p) && Time.time >= invulnUntil) TakeHit(p);
                return; // aturdido no lastima
            }
            p.Die();
        }

        void TakeHit(PlayerDeathHandler p)
        {
            invulnUntil = Time.time + 0.5f;
            hitsLeft = Mathf.Max(0, hitsLeft - 1);
            HazardUtil.DashRefill(p, transform.position);
            HazardUtil.Shake(0.26f, 0.28f);
            state = State.Hurt;
            stateTimer = 0f;
            UpdateSeals();
        }

        void UpdateHurt()
        {
            float dur = 0.45f;
            float shake = 0.1f * (1f - Mathf.Clamp01(stateTimer / dur));
            transform.position = stunTo + new Vector3(Random.Range(-shake, shake), Random.Range(-shake, shake), 0f);
            if (spriteRenderer != null)
            {
                Sprite sp = TrueForm ? HazardUtil.Loop(trueHurtFrames, stateTimer, 0.06f) : HazardUtil.Loop(damageFrames, stateTimer, 0.07f);
                if (sp != null) spriteRenderer.sprite = sp;
                bool flash = Mathf.Repeat(Time.time * 24f, 1f) < 0.5f;
                spriteRenderer.color = flash ? new Color(1f, 0.65f, 0.85f, 1f) : Color.white;
            }
            if (stateTimer < dur) return;
            if (spriteRenderer != null) spriteRenderer.color = Color.white;

            if (hitsLeft > 0)
            {
                shieldLeft = ShieldFor(phase);
                shieldBreakTimer = -1f;
                if (TrueForm) { state = State.Hover; stateTimer = 0f; attackCooldown = 1f; transform.position = stunTo; }
                else BeginTeleport();
                return;
            }

            // fase terminada
            if (phase == 0)
            {
                phase = 1;
                ResetPhase(false);
                Toast("¡FASE 2!", "EL VILLANO SE ENFURECE", 2.6f, true);
                BeginTeleport();
            }
            else if (phase == 1)
            {
                phase = 2;
                state = State.Transform;
                stateTimer = 0f;
                slamFrom = transform.position;
                ClearAllSpells();
            }
            else
            {
                Defeat();
            }
        }

        // ------------------------------------------------------------------ transformación

        void UpdateTransform()
        {
            const float dur = 2.6f;
            Vector3 to = new Vector3(arenaBounds.center.x, floorY + 10.2f, 0f);
            float u = Mathf.Clamp01(stateTimer / 1.0f);
            Vector3 p = Vector3.Lerp(slamFrom, to, Mathf.SmoothStep(0f, 1f, u));
            float shake = stateTimer > 1f ? 0.12f : 0f;
            transform.position = p + new Vector3(Random.Range(-shake, shake), Random.Range(-shake, shake), 0f);
            bool swapped = stateTimer >= 1.6f;
            if (spriteRenderer != null)
            {
                Sprite sp = swapped ? HazardUtil.Loop(trueCastFrames, stateTimer, 0.08f) : HazardUtil.Loop(castFrames, stateTimer, 0.06f);
                if (sp != null) spriteRenderer.sprite = sp;
                bool flash = stateTimer > 1f && stateTimer < 1.8f && Mathf.Repeat(Time.time * 18f, 1f) < 0.5f;
                spriteRenderer.color = flash ? new Color(1f, 0.8f, 1f, 1f) : Color.white;
            }
            if (stateTimer >= 1.6f && stateTimer - Time.deltaTime < 1.6f)
            {
                HazardUtil.Shake(0.35f, 0.5f);
                if (col != null) col.radius = trueRadius;
                Toast("¡FORMA VERDADERA!", "SU ESCUDO AGUANTA DOS HECHIZOS - SALTA SUS ONDAS", 3.4f, true);
            }
            if (stateTimer >= dur)
            {
                if (spriteRenderer != null) spriteRenderer.color = Color.white;
                ResetPhase(false);
                phaseTime = 0f;
                transform.position = to;
                EnterHover(1.2f);
            }
        }

        // ------------------------------------------------------------------ derrota

        void Defeat()
        {
            state = State.Defeated;
            stateTimer = 0f;
            if (col != null) col.enabled = false;
            ClearAllSpells();
            SetArenaHazardsSuppressed(true);
            UpdateSeals();
            if (bossGate != null) bossGate.Open();
            HazardUtil.Shake(0.4f, 0.6f);
            Toast("¡VILLANO DERROTADO!", "LA HECHICERA TE ESPERA EN LA SIGUIENTE SALA", 5f, true);
        }

        void UpdateDefeat()
        {
            if (spriteRenderer == null || !spriteRenderer.enabled) return;
            Sprite sp;
            if (HazardUtil.Once(trueDefeatFrames != null && trueDefeatFrames.Length > 0 ? trueDefeatFrames : defeatFrames, stateTimer, 0.14f, out sp))
            {
                if (sp != null) spriteRenderer.sprite = sp;
            }
            else
            {
                spriteRenderer.enabled = false;
                if (glow != null) glow.enabled = false;
            }
        }

        // ================================================================== visuales

        void PlayIdle()
        {
            if (spriteRenderer == null) return;
            Sprite sp = TrueForm ? HazardUtil.Loop(trueIdleFrames, animTimer, 0.12f) : HazardUtil.Loop(idleFrames, animTimer, 0.11f);
            if (sp != null) spriteRenderer.sprite = sp;
            spriteRenderer.color = Color.white;
        }

        void PlayCast()
        {
            if (spriteRenderer == null) return;
            Sprite sp = TrueForm ? HazardUtil.Loop(trueCastFrames, animTimer, 0.08f) : HazardUtil.Loop(castFrames, animTimer, 0.07f);
            if (sp != null) spriteRenderer.sprite = sp;
        }

        void UpdateShieldVisual(float dt)
        {
            if (shieldRenderer == null) return;
            bool up = state != State.Stunned && state != State.Hurt && state != State.Defeated && state != State.Transform
                      && !(state == State.Teleport && stateTimer > 0.2f && stateTimer < 0.5f);
            float scale = (TrueForm ? 3.6f : 2.6f) / 2f;
            if (shieldBreakTimer >= 0f)
            {
                shieldBreakTimer += dt;
                Sprite sp;
                if (HazardUtil.Once(shieldBreakFrames, shieldBreakTimer, 0.07f, out sp))
                {
                    shieldRenderer.enabled = true;
                    shieldRenderer.sprite = sp;
                    shieldRenderer.transform.localScale = new Vector3(scale * (1f + shieldBreakTimer), scale * (1f + shieldBreakTimer), 1f);
                    return;
                }
                if (shieldLeft <= 0) shieldBreakTimer = -1f;
                else shieldBreakTimer = -1f;
            }
            shieldRenderer.enabled = up && state != State.Dormant;
            if (!shieldRenderer.enabled) return;
            Sprite s = HazardUtil.Loop(shieldFrames, animTimer, 0.1f);
            if (s != null) shieldRenderer.sprite = s;
            float pulse = 1f + 0.04f * Mathf.Sin(Time.time * 6f);
            shieldRenderer.transform.localScale = new Vector3(scale * pulse, scale * pulse, 1f);
            int full = ShieldFor(phase);
            float a = full > 1 && shieldLeft < full ? 0.55f : 0.95f;
            shieldRenderer.color = new Color(1f, 1f, 1f, a);
        }

        void UpdateGlow()
        {
            if (glow == null) return;
            if (state == State.Defeated) return;
            Color c = state == State.Stunned ? StunGlow : (TrueForm ? TrueGlow : (phase == 1 ? Enraged : Crimson));
            float s = TrueForm ? 5.2f : 3.6f;
            glow.color = c;
            glow.transform.localScale = new Vector3(s, s, 1f);
        }

        void UpdateSeals()
        {
            if (sealRenderers == null) return;
            for (int i = 0; i < sealRenderers.Length; i++)
                if (sealRenderers[i] != null) sealRenderers[i].enabled = false; // la barra de arriba muestra la vida
        }

        static void Toast(string main, string sub, float seconds, bool interrupt)
        {
            if (LevelDirector.Instance != null && LevelDirector.Instance.hud != null)
                LevelDirector.Instance.hud.Toast(main, sub, seconds, interrupt);
        }

        // ================================================================== arena y reinicio

        void ApplyHazards()
        {
            hazardsDirty = false;
            bool defeated = state == State.Defeated;
            bool orbsOn = !defeated && phase >= 1;
            if (arenaOrbs != null)
                for (int i = 0; i < arenaOrbs.Length; i++)
                    if (arenaOrbs[i] != null) arenaOrbs[i].SetSuppressed(!orbsOn);
            if (arenaConduits != null)
                for (int i = 0; i < arenaConduits.Length; i++)
                    if (arenaConduits[i] != null) arenaConduits[i].SetSuppressed(!orbsOn);
            if (arenaSkulls != null)
                for (int i = 0; i < arenaSkulls.Length; i++)
                    if (arenaSkulls[i] != null) arenaSkulls[i].SetSuppressed(defeated);
        }

        void SetArenaHazardsSuppressed(bool suppressed)
        {
            hazardsDirty = true;
            if (suppressed) ApplyHazards();
        }

        void ResetPhase(bool full)
        {
            hitsLeft = HitsFor(phase);
            shieldLeft = ShieldFor(phase);
            shieldBreakTimer = -1f;
            attackStep = 0;
            phaseTime = 0f;
            teleportCooldown = TeleportEvery();
            hazardsDirty = true;
            if (full)
            {
                anchorIndex = 0;
                if (phasePositions != null && phasePositions.Length > 0)
                    anchorPos = new Vector3(phasePositions[0].x, phasePositions[0].y, 0f);
                else
                    anchorPos = new Vector3(arenaBounds.center.x, floorY + 8f, 0f);
                transform.position = anchorPos;
            }
            if (col != null)
            {
                col.enabled = true;
                col.radius = TrueForm ? trueRadius : villainRadius;
            }
            if (spriteRenderer != null)
            {
                spriteRenderer.enabled = true;
                spriteRenderer.color = Color.white;
            }
            if (glow != null) glow.enabled = true;
            if (arenaSkulls != null)
                for (int i = 0; i < arenaSkulls.Length; i++)
                    if (arenaSkulls[i] != null) arenaSkulls[i].Revive();
            UpdateSeals();
        }

        void ClearHostileSpells()
        {
            for (int i = spells.Count - 1; i >= 0; i--)
                if (spells[i] != null && !spells[i].Returned) spells[i].Explode();
        }

        void ClearAllSpells()
        {
            for (int i = spells.Count - 1; i >= 0; i--)
                if (spells[i] != null) spells[i].Explode();
            spells.Clear();
            for (int i = 0; i < waves.Count; i++)
                if (waves[i] != null) waves[i].Vanish();
            waves.Clear();
        }

        public void ResetForRespawn()
        {
            ClearAllSpells();
            if (state == State.Defeated)
            {
                hazardsDirty = true;
                return;
            }
            // Se repite solo la fase en curso (checkpoint por fase). Si la pelea no empezó, vuelve a esperar.
            if (phase >= 2 && spriteRenderer != null && trueIdleFrames != null && trueIdleFrames.Length > 0)
                spriteRenderer.sprite = trueIdleFrames[0];
            ResetPhase(true);
            if (TrueForm)
            {
                anchorPos = new Vector3(arenaBounds.center.x, floorY + 10.2f, 0f);
                transform.position = anchorPos;
            }
            if (bossGate != null) bossGate.Close();
            // vuelve a esperar a que el gato entre a la arena (el aviso de presentación ya no se repite)
            state = State.Dormant;
            stateTimer = 0f;
            invulnUntil = -99f;
        }

        // ================================================================== HUD

        void OnGUI()
        {
            if (state == State.Defeated || state == State.Dormant || PauseMenu.Paused) return;
            if (!HazardUtil.PlayerInRect(arenaBounds)) return;
            LevelDirector dir = LevelDirector.Instance;
            LevelHUD hud = dir != null ? dir.hud : null;
            if (hud == null || hud.font == null) return;

            float s = Mathf.Max(1f, Mathf.Round(Screen.height / Mathf.Max(100f, hud.referenceHeight)));
            float cx = Screen.width * 0.5f;
            float panelW = 150f * s;
            float panelH = 27f * s;
            float x0 = cx - panelW * 0.5f;
            float y0 = 4f * s;

            Color prev = GUI.color;
            GUI.color = BarBg;
            GUI.DrawTexture(new Rect(x0, y0, panelW, panelH), Texture2D.whiteTexture);
            GUI.color = prev;

            string title = TrueForm ? "EL VILLANO - FORMA VERDADERA" : (phase == 1 ? "EL VILLANO - FURIOSO" : "EL VILLANO");
            hud.DrawText(title, cx, y0 + 2f * s, s, BarGold, PixelTextAlign.Center);

            // golpes que faltan en esta fase + fases
            int total = HitsFor(phase);
            float pipW = 18f * s, pipH = 4f * s, gap = 4f * s;
            float totalW = total * pipW + (total - 1) * gap;
            float px0 = cx - totalW * 0.5f;
            float py = y0 + 12f * s;
            for (int i = 0; i < total; i++)
            {
                GUI.color = i < hitsLeft ? PipOn : PipOff;
                GUI.DrawTexture(new Rect(px0 + i * (pipW + gap), py, pipW, pipH), Texture2D.whiteTexture);
            }
            GUI.color = prev;

            string sub;
            Color subCol;
            if (state == State.Stunned) { sub = "¡ATURDIDO! - ¡DASH!"; subCol = Mathf.Repeat(Time.time * 4f, 1f) < 0.5f ? BarGold : PipOn; }
            else if (state == State.Transform) { sub = "..."; subCol = BarGold; }
            else
            {
                int full = ShieldFor(phase);
                sub = "ESCUDO " + new string('I', Mathf.Max(0, shieldLeft)) + new string('.', Mathf.Max(0, full - shieldLeft)) + "   FASE " + (phase + 1) + "/3";
                subCol = ShieldCol;
            }
            hud.DrawText(sub, cx, y0 + 18f * s, s, subCol, PixelTextAlign.Center);
        }
    }
}
