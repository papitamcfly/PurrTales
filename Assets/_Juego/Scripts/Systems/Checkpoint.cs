using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Checkpoint por trigger: al tocarlo el jugador queda registrado como punto de reaparición.
    /// La posición de reaparición es transform.position + respawnOffset.
    /// </summary>
    [RequireComponent(typeof(Collider2D))]
    public class Checkpoint : MonoBehaviour
    {
        public Vector2 respawnOffset = new Vector2(0f, 0.5f);
        public SpriteRenderer flagRenderer;
        public Color inactiveColor = new Color(0.45f, 0.45f, 0.5f, 1f);
        public Color activeColor = new Color(0.35f, 1f, 0.55f, 1f);

        [Header("Animación (opcional)")]
        [Tooltip("Si se asigna, el farol se anima con estos cuadros en lugar de cambiar de color.")]
        public SpriteRenderer animRenderer;
        public Sprite[] idleFrames;
        public Sprite[] activeFrames;
        public float frameDuration = 0.12f;
        [Tooltip("Halo que se enciende cuando el checkpoint está activo.")]
        public SpriteRenderer activeGlow;

        bool isActiveVisual;
        float activatedAt = -99f;

        public Vector3 RespawnPosition
        {
            get { return transform.position + (Vector3)respawnOffset; }
        }

        void Awake()
        {
            Collider2D col = GetComponent<Collider2D>();
            if (col != null) col.isTrigger = true;
            SetActiveVisual(false);
        }

        void OnTriggerEnter2D(Collider2D other)
        {
            if (CheckpointManager.Instance == null) return;
            Rigidbody2D body = other.attachedRigidbody;
            if (body == null) return;
            PlayerDeathHandler player = body.GetComponent<PlayerDeathHandler>();
            if (player == null || player.IsDead) return;
            CheckpointManager.Instance.SetCheckpoint(this);
        }

        public void SetActiveVisual(bool active)
        {
            if (active && !isActiveVisual) activatedAt = Time.time;
            isActiveVisual = active;
            if (flagRenderer != null) flagRenderer.color = active ? activeColor : inactiveColor;
            if (activeGlow != null) activeGlow.enabled = active;
        }

        void Update()
        {
            if (animRenderer == null) return;
            Sprite[] frames = isActiveVisual && activeFrames != null && activeFrames.Length > 0 ? activeFrames : idleFrames;
            if (frames == null || frames.Length == 0) return;
            animRenderer.sprite = frames[Mathf.FloorToInt(Time.time / Mathf.Max(0.01f, frameDuration)) % frames.Length];
            // Pequeño "salto" al encenderse.
            float k = Mathf.Clamp01((Time.time - activatedAt) / 0.25f);
            float pop = isActiveVisual ? Mathf.Sin(k * Mathf.PI) * 0.15f : 0f;
            animRenderer.transform.localScale = new Vector3(1f + pop, 1f + pop, 1f);
        }

        void OnDrawGizmos()
        {
            Gizmos.color = Color.green;
            Gizmos.DrawWireSphere(RespawnPosition, 0.25f);
        }
    }
}
