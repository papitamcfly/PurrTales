using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Lo que la Torre le hace al gato en cada paso de física, antes de que PlayerMovement calcule su velocidad:
    /// runas de impulso, senda de prisa y escarcha bajo los pies, zonas de levedad, viento y aplastamiento.
    /// También expone al gato para burbujas, cañones y plataformas.
    /// </summary>
    [DefaultExecutionOrder(-60)]
    [DisallowMultipleComponent]
    public class TowerPlayer : MonoBehaviour
    {
        public static TowerPlayer Instance { get; private set; }

        public PlayerDeathHandler death;
        public PlayerMovement movement;
        public PlayerDash dash;
        public Rigidbody2D body;
        public PortalTraveler traveler;

        [Tooltip("Margen por lado al revisar si un sólido móvil aplastó al gato.")]
        public float crushShrink = 0.2f;

        public bool Alive { get { return death != null && !death.IsDead; } }
        /// <summary>Rapidez para velo y gong: la mayor entre la actual y la de antes del último choque.</summary>
        public float Speed
        {
            get
            {
                float v = body != null ? body.linearVelocity.magnitude : 0f;
                if (traveler != null) v = Mathf.Max(v, traveler.PreStepVelocity.magnitude);
                return v;
            }
        }

        /// <summary>Rapidez horizontal para el gong (se golpea de lado): la mayor entre la actual y la de antes del último choque.</summary>
        public float HorizontalSpeed
        {
            get
            {
                float v = body != null ? Mathf.Abs(body.linearVelocity.x) : 0f;
                if (traveler != null) v = Mathf.Max(v, Mathf.Abs(traveler.PreStepVelocity.x));
                return v;
            }
        }

        readonly System.Collections.Generic.List<RaycastHit2D> castHits = new System.Collections.Generic.List<RaycastHit2D>(4);
        float runeFlashUntil;

        void Awake()
        {
            Instance = this;
            if (death == null) death = GetComponent<PlayerDeathHandler>();
            if (movement == null) movement = GetComponent<PlayerMovement>();
            if (dash == null) dash = GetComponent<PlayerDash>();
            if (body == null) body = GetComponent<Rigidbody2D>();
            if (traveler == null) traveler = GetComponent<PortalTraveler>();
        }

        float lastRespawn = -9f;

        void OnEnable()
        {
            if (death != null) death.Respawned += OnRespawned;
        }

        void OnDisable()
        {
            if (death != null) death.Respawned -= OnRespawned;
        }

        void OnRespawned()
        {
            lastRespawn = Time.time;
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        public bool TryBounds(out Bounds b)
        {
            b = new Bounds();
            if (movement == null || movement.bodyCollider == null) return false;
            b = movement.bodyCollider.bounds;
            return true;
        }

        void FixedUpdate()
        {
            if (movement == null || body == null) return;
            movement.gravityMultiplier = 1f;
            movement.fallSpeedCap = 0f;
            movement.slickSurface = 0;
            movement.updraft = false;
            if (!Alive || !body.simulated) return;

            TowerLevel.Spec s = TowerLevel.S;
            movement.frostAccelFraction = s.frostAccel;
            movement.frostDeceleration = s.frostDecel;
            Bounds b;
            if (!TryBounds(out b)) return;

            bool dashing = dash != null && dash.IsDashing;
            bool grounded = movement.IsGrounded || movement.CheckGrounded();

            // ---- bajo los pies: runas, senda de prisa, escarcha
            if (grounded && !movement.IsCaptured)
            {
                bool runeR = false, runeL = false, frost = false, haste = false;
                int cy = Mathf.FloorToInt(b.min.y - 0.05f);
                int x0 = Mathf.FloorToInt(b.center.x - b.extents.x * 0.9f);
                int x1 = Mathf.FloorToInt(b.center.x + b.extents.x * 0.9f - 1e-4f);
                for (int cx = x0; cx <= x1; cx++)
                {
                    char ch = TowerLevel.At(new Vector2Int(cx, cy));
                    if (ch == ')') runeR = true;
                    else if (ch == '(') runeL = true;
                    else if (ch == 'i') frost = true;
                    else if (ch == 'k') haste = true;
                }
                if (frost) movement.slickSurface = 2;
                else if (haste) movement.slickSurface = 1;
                if (!dashing && (runeR || runeL))
                {
                    int dir = runeR ? 1 : -1;
                    float vx = body.linearVelocity.x;
                    if (vx * dir < s.runeSpeed - 2f) HazardUtil.Shake(0.04f, 0.08f);   // arranque: pequeño golpe
                    movement.Boost(dir, s.runeSpeed, s.runeKeep);
                    runeFlashUntil = Time.time + 0.2f;
                }
            }

            // ---- estela mientras dura el impulso de la runa
            UpdateTrail(dashing);

            // ---- zonas de levedad
            Vector2 c = b.center;
            if (!dashing)
            {
                var zones = TowerLowGravity.All;
                for (int i = 0; i < zones.Count; i++)
                {
                    if (zones[i] != null && zones[i].rect.Contains(c))
                    {
                        movement.gravityMultiplier = s.lowGravity;
                        movement.fallSpeedCap = s.lowGravityFall;
                        break;
                    }
                }
            }

            // ---- viento
            var winds = TowerWind.All;
            for (int i = 0; i < winds.Count; i++)
            {
                TowerWind w = winds[i];
                if (w == null || !w.Active || !w.rect.Contains(c)) continue;
                float step = w.speed * Time.fixedDeltaTime;
                if (w.direction.x != 0) Push(new Vector2(Mathf.Sign(w.direction.x), 0f), step);
                if (w.direction.y > 0) movement.updraft = true;
                else if (w.direction.y < 0) Push(Vector2.down, step);
            }

            // ---- aplastado: solo si un sólido móvil (engrane, aplastador, bloque de eco...) lo está tocando
            // y el gato quedó metido en un sólido (el móvil mismo o la pared contra la que lo empujó).
            if (Time.time - lastRespawn < 0.3f) return;
            Collider2D[] touching = Physics2D.OverlapBoxAll(c, (Vector2)b.size + new Vector2(0.1f, 0.1f), 0f, TowerLevel.SolidMask);
            bool moverNear = false;
            for (int i = 0; i < touching.Length && !moverNear; i++)
                if (touching[i] != null && !touching[i].isTrigger && touching[i].GetComponent<TowerMover>() != null) moverNear = true;
            if (!moverNear) return;
            Vector2 size = new Vector2(Mathf.Max(0.05f, b.size.x - crushShrink * 2f), Mathf.Max(0.05f, b.size.y - crushShrink * 2f));
            Collider2D[] crushHits = Physics2D.OverlapBoxAll(c, size, 0f, TowerLevel.SolidMask);
            for (int i = 0; i < crushHits.Length; i++)
            {
                if (crushHits[i] == null || crushHits[i].isTrigger || crushHits[i].attachedRigidbody == body) continue;
                death.Die();
                return;
            }
        }

        /// <summary>Desplaza al gato sin atravesar sólidos (viento).</summary>
        void Push(Vector2 dir, float distance)
        {
            var filter = new ContactFilter2D();
            filter.useTriggers = false;
            filter.SetLayerMask(HazardUtil.SolidMask);
            int n = body.Cast(dir, filter, castHits, distance + 0.02f);
            float d = distance;
            for (int i = 0; i < n && i < castHits.Count; i++)
            {
                if (castHits[i].collider == null || castHits[i].collider.isTrigger) continue;
                // el piso o el techo que solo roza por un costado no frena el empuje
                if (Vector2.Dot(castHits[i].normal, dir) > -0.5f) continue;
                d = Mathf.Min(d, Mathf.Max(0f, castHits[i].distance - 0.02f));
            }
            if (d > 0f) body.position += dir * d;
        }

        public bool RuneFlash { get { return Time.time < runeFlashUntil; } }

        bool trailOn;

        void UpdateTrail(bool dashing)
        {
            TrailRenderer trail = dash != null ? dash.trail : null;
            if (trail == null) return;
            bool want = movement.HasMomentum && Mathf.Abs(body.linearVelocity.x) > movement.maxRunSpeed + 0.5f;
            if (want && !trailOn) { trail.emitting = true; trailOn = true; }
            else if (!want && trailOn)
            {
                trailOn = false;
                if (!dashing) trail.emitting = false;
            }
        }
    }
}
