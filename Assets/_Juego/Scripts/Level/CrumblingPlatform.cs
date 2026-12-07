using UnityEngine;
using UnityEngine.Events;

namespace PurrTales
{
    /// <summary>
    /// Plataforma frágil de un tile. Al pararse encima: se agrieta y tiembla (<see cref="crackTime"/>), luego se rompe
    /// (el collider se apaga y el gato cae) y reaparece a los <see cref="respawnTime"/> s (si el jugador estorba, espera).
    /// También reaparece de inmediato cuando el jugador reaparece. Puede ser de un sentido (como la madera).
    /// Cuadros (N1_Plataforma_Fragil): 0 intacta, 1-3 grietas, 4-6 rotura, 7 escombros.
    /// </summary>
    [RequireComponent(typeof(BoxCollider2D))]
    public class CrumblingPlatform : MonoBehaviour, ILevelResettable
    {
        public enum CrumbleState { Intact, Cracking, Breaking, Gone }

        public SpriteRenderer spriteRenderer;
        public Sprite[] frames;
        [Tooltip("Segundos de grietas y temblor antes de romperse.")]
        public float crackTime = 0.35f;
        [Tooltip("Segundos de la animación de rotura.")]
        public float breakTime = 0.3f;
        [Tooltip("Segundos hasta reaparecer (cuenta desde que se rompe).")]
        public float respawnTime = 2f;
        public float shakeAmount = 0.04f;
        [Tooltip("Margen vertical para considerar que el jugador está parado encima.")]
        public float standTolerance = 0.14f;
        [Tooltip("Plataforma de un sentido (se atraviesa desde abajo). La capa OneWay la pone el constructor del nivel.")]
        public bool oneWay;

        [Tooltip("Plataformas que se agrietan junto con esta (por ejemplo, las demás losas de una misma tabla).")]
        public CrumblingPlatform[] linked;

        public UnityEvent onCrack;
        public UnityEvent onBreak;
        public UnityEvent onRestore;

        public CrumbleState State { get { return state; } }

        BoxCollider2D col;
        CrumbleState state = CrumbleState.Intact;
        float stateTime;
        Vector3 spriteHome;

        void Awake()
        {
            col = GetComponent<BoxCollider2D>();
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
            if (spriteRenderer != null) spriteHome = spriteRenderer.transform.localPosition;
            HazardRegistry.Register(this, "crumble", "PLATAFORMA FRÁGIL", "SE ROMPE POCO DESPUÉS DE PISARLA - NO TE QUEDES");
        }

        void OnEnable() { LevelSession.Register(this); }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            HazardRegistry.Unregister(this);
        }

        void OnCollisionEnter2D(Collision2D collision) { Step(collision); }
        void OnCollisionStay2D(Collision2D collision) { Step(collision); }

        void Step(Collision2D collision)
        {
            if (state != CrumbleState.Intact) return;
            if (HazardUtil.FromCollider(collision.collider) == null) return;
            // Solo cuenta si el jugador está encima (sus pies sobre la cara superior).
            if (collision.collider.bounds.min.y < col.bounds.max.y - standTolerance) return;
            Trigger();
        }

        /// <summary>Empieza a agrietarse (y arrastra a las plataformas enlazadas).</summary>
        public void Trigger()
        {
            if (state != CrumbleState.Intact) return;
            Enter(CrumbleState.Cracking);
            if (linked == null) return;
            for (int i = 0; i < linked.Length; i++)
                if (linked[i] != null && linked[i] != this) linked[i].Trigger();
        }

        void Enter(CrumbleState next)
        {
            state = next;
            stateTime = 0f;
            switch (next)
            {
                case CrumbleState.Cracking:
                    if (onCrack != null) onCrack.Invoke();
                    GameAudio.PlayAt("crumble_crack", transform.position);
                    HazardUtil.Shake(0.02f, 0.1f);
                    break;
                case CrumbleState.Breaking:
                    col.enabled = false;
                    if (onBreak != null) onBreak.Invoke();
                    GameAudio.PlayAt("crumble_break", transform.position);
                    HazardUtil.Shake(0.04f, 0.1f);
                    break;
                case CrumbleState.Gone:
                    if (spriteRenderer != null) spriteRenderer.enabled = false;
                    break;
            }
        }

        void Update()
        {
            if (spriteRenderer == null || frames == null || frames.Length == 0) return;
            stateTime += Time.deltaTime;
            switch (state)
            {
                case CrumbleState.Intact:
                    spriteRenderer.sprite = frames[0];
                    break;
                case CrumbleState.Cracking:
                {
                    float u = Mathf.Clamp01(stateTime / Mathf.Max(0.01f, crackTime));
                    int last = Mathf.Min(3, frames.Length - 1);
                    spriteRenderer.sprite = frames[Mathf.Clamp(1 + Mathf.FloorToInt(u * 3f), 0, last)];
                    float amp = shakeAmount * (0.4f + u);
                    spriteRenderer.transform.localPosition = spriteHome + new Vector3(Random.Range(-amp, amp), Random.Range(-amp, amp) * 0.5f, 0f);
                    if (stateTime >= crackTime) Enter(CrumbleState.Breaking);
                    break;
                }
                case CrumbleState.Breaking:
                {
                    spriteRenderer.transform.localPosition = spriteHome;
                    int i = 4 + Mathf.FloorToInt(stateTime / Mathf.Max(0.01f, breakTime) * 3f);
                    if (i > 6)
                    {
                        spriteRenderer.sprite = frames[Mathf.Min(7, frames.Length - 1)];
                        Enter(CrumbleState.Gone);
                    }
                    else spriteRenderer.sprite = frames[Mathf.Min(i, frames.Length - 1)];
                    break;
                }
                case CrumbleState.Gone:
                    if (stateTime >= respawnTime - breakTime && !PlayerInTheWay())
                    {
                        Restore();
                        GameAudio.PlayAt("crumble_restore", transform.position, 0.7f);
                    }
                    break;
            }
        }

        bool PlayerInTheWay()
        {
            Bounds b = col.bounds;
            Collider2D[] hits = Physics2D.OverlapBoxAll(b.center, b.size * 0.98f, 0f);
            for (int i = 0; i < hits.Length; i++)
                if (HazardUtil.FromCollider(hits[i]) != null) return true;
            return false;
        }

        void Restore()
        {
            state = CrumbleState.Intact;
            stateTime = 0f;
            col.enabled = true;
            if (spriteRenderer != null)
            {
                spriteRenderer.enabled = true;
                spriteRenderer.transform.localPosition = spriteHome;
                if (frames != null && frames.Length > 0) spriteRenderer.sprite = frames[0];
            }
            if (onRestore != null) onRestore.Invoke();
        }

        public void ResetForRespawn()
        {
            if (state != CrumbleState.Intact || !col.enabled) Restore();
            state = CrumbleState.Intact;
            stateTime = 0f;
        }
    }
}
