using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Orbe oscuro de La Fortaleza (definido en el array "orbs" de Nivel3_Salas.json).
    /// Patrulla en ping-pong continuo entre <see cref="pointA"/> y <see cref="pointB"/> a velocidad constante
    /// con fase inicial determinista (idéntica a sim.py). Siempre letal al contacto, incluso durante un dash.
    /// </summary>
    [RequireComponent(typeof(CircleCollider2D))]
    public class DarkOrb : MonoBehaviour, ILevelResettable
    {
        [Header("Visuales")]
        public SpriteRenderer spriteRenderer;
        [Tooltip("Los 8 cuadros de N3_Orbe_Oscuro.")]
        public Sprite[] frames;
        public SpriteRenderer glow;
        public float frameDuration = 0.08f;

        [Header("Patrulla")]
        public Vector2 pointA;
        public Vector2 pointB;
        public float speed = 3.5f;
        [Tooltip("Fase inicial en segundos (idéntica a phase en Nivel3_Salas.json).")]
        public float initialPhase = 0f;
        [Tooltip("Reloj de sala: arranca al entrar en la sala y se reinicia al reaparecer.")]
        public RoomClock clock = new RoomClock();

        CircleCollider2D col;
        Rigidbody2D rb;
        bool suppressed;
        float animTimer;

        void Awake()
        {
            col = GetComponent<CircleCollider2D>();
            col.isTrigger = true;
            rb = HazardUtil.EnsureKinematic(gameObject);
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
            ApplyPosition(PosAt(0f));
            HazardRegistry.Register(this, "dark-orb", "ORBE OSCURO", "PROYECTIL ARCANO LETAL - ESQUÍVALO, INCLUSO CON DASH");
        }

        void OnEnable()
        {
            LevelSession.Register(this);
        }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            HazardRegistry.Unregister(this);
        }

        void FixedUpdate()
        {
            if (suppressed) return;
            if (clock.Tick(Time.fixedDeltaTime))
                ApplyPosition(PosAt(clock.Elapsed));
            else
                ApplyPosition(PosAt(0f));
        }

        void Update()
        {
            if (suppressed) return;
            animTimer += Time.deltaTime;
            if (spriteRenderer != null)
            {
                Sprite sp = HazardUtil.Loop(frames, animTimer, frameDuration);
                if (sp != null) spriteRenderer.sprite = sp;
            }
        }

        Vector2 PosAt(float t)
        {
            float dist = Vector2.Distance(pointA, pointB);
            if (dist < 1e-4f || speed <= 0f) return pointA;
            float period = 2f * dist / speed;
            float u = Mathf.Repeat(t + initialPhase, period) / period;
            float f = u < 0.5f ? 2f * u : 2f * (1f - u);
            return Vector2.LerpUnclamped(pointA, pointB, f);
        }

        void ApplyPosition(Vector2 p)
        {
            if (rb != null) rb.MovePosition(p);
            transform.position = new Vector3(p.x, p.y, transform.position.z);
        }

        void OnTriggerEnter2D(Collider2D other) { Touch(other); }
        void OnTriggerStay2D(Collider2D other) { Touch(other); }

        void Touch(Collider2D other)
        {
            if (suppressed) return;
            PlayerDeathHandler p = HazardUtil.FromCollider(other);
            if (p != null) p.Die();
        }

        /// <summary>Desactiva o reactiva el orbe desde el Jefe Final (al derrotarlo).</summary>
        public void SetSuppressed(bool value)
        {
            suppressed = value;
            if (col != null) col.enabled = !suppressed;
            if (spriteRenderer != null) spriteRenderer.enabled = !suppressed;
            if (glow != null) glow.enabled = !suppressed;
        }

        public void ResetForRespawn()
        {
            suppressed = false;
            clock.Reset();
            if (col != null) col.enabled = true;
            if (spriteRenderer != null) spriteRenderer.enabled = true;
            if (glow != null) glow.enabled = true;
            Vector2 p0 = PosAt(0f);
            transform.position = new Vector3(p0.x, p0.y, transform.position.z);
            if (rb != null) rb.position = p0;
        }
    }
}
