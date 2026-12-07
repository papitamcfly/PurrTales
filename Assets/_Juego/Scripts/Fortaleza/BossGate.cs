using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Barrera mágica del Salón del Trono (Sala 19, salida derecha R:19).
    /// Bloquea físicamente el paso mientras el Villano esté vivo (capa Ground, sin superficie de portal).
    /// Al derrotarlo se disuelve con efecto visual; si el jugador muere en Sala 19 vuelve a cerrarse.
    /// </summary>
    [RequireComponent(typeof(BoxCollider2D))]
    public class BossGate : MonoBehaviour, ILevelResettable
    {
        [Header("Visuales")]
        public SpriteRenderer barrierRenderer;
        public Sprite[] barrierFrames;
        public SpriteRenderer glow;
        public float frameDuration = 0.08f;
        public float dissolveDuration = 0.45f;

        static readonly Color BarrierTint = new Color(0.88f, 0.32f, 0.96f, 0.92f);
        static readonly Color GlowTint = new Color(0.82f, 0.25f, 1f, 0.5f);

        BoxCollider2D col;
        bool isOpen;
        bool dissolving;
        float dissolveTimer;
        Vector3 baseVisualScale = Vector3.one;
        float animTimer;

        public bool IsOpen { get { return isOpen; } }

        void Awake()
        {
            col = GetComponent<BoxCollider2D>();
            col.isTrigger = false;
            if (barrierRenderer == null) barrierRenderer = GetComponentInChildren<SpriteRenderer>();
            if (barrierRenderer != null) baseVisualScale = barrierRenderer.transform.localScale;
            Close();
        }

        void OnEnable()
        {
            LevelSession.Register(this);
        }

        void OnDisable()
        {
            LevelSession.Unregister(this);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            animTimer += dt;

            if (dissolving)
            {
                dissolveTimer += dt;
                float u = Mathf.Clamp01(dissolveTimer / Mathf.Max(0.05f, dissolveDuration));
                float alpha = 1f - u;
                if (barrierRenderer != null)
                {
                    Color c = Color.Lerp(Color.white, BarrierTint, u);
                    c.a = alpha;
                    barrierRenderer.color = c;
                    barrierRenderer.transform.localScale = new Vector3(baseVisualScale.x * (1f - u * 0.85f), baseVisualScale.y * (1f + u * 0.15f), baseVisualScale.z);
                }
                if (glow != null)
                {
                    Color gc = GlowTint;
                    gc.a = GlowTint.a * alpha;
                    glow.color = gc;
                }
                if (u >= 1f)
                {
                    dissolving = false;
                    if (barrierRenderer != null) barrierRenderer.enabled = false;
                    if (glow != null) glow.enabled = false;
                }
                return;
            }

            if (isOpen) return;

            if (barrierRenderer != null)
            {
                Sprite sp = HazardUtil.Loop(barrierFrames, animTimer, frameDuration);
                if (sp != null) barrierRenderer.sprite = sp;
                float pulse = 0.84f + 0.16f * Mathf.Sin(Time.time * 7f);
                Color c = BarrierTint;
                c.a = pulse;
                barrierRenderer.color = c;
            }
            if (glow != null)
            {
                float pulse = 0.75f + 0.25f * Mathf.Sin(Time.time * 5.5f);
                Color gc = GlowTint;
                gc.a = GlowTint.a * pulse;
                glow.color = gc;
            }
        }

        /// <summary>Abre la barrera con efecto de disolución (llamado por VillainBoss al morir).</summary>
        public void Open()
        {
            if (isOpen) return;
            isOpen = true;
            dissolving = true;
            dissolveTimer = 0f;
            if (col != null) col.enabled = false;
            HazardUtil.Shake(0.18f, 0.22f);
        }

        /// <summary>Cierra la barrera inmediatamente.</summary>
        public void Close()
        {
            isOpen = false;
            dissolving = false;
            dissolveTimer = 0f;
            if (col != null) col.enabled = true;
            if (barrierRenderer != null)
            {
                barrierRenderer.enabled = true;
                barrierRenderer.color = BarrierTint;
                barrierRenderer.transform.localScale = baseVisualScale;
            }
            if (glow != null)
            {
                glow.enabled = true;
                glow.color = GlowTint;
            }
        }

        public void ResetForRespawn()
        {
            Close();
        }
    }
}
