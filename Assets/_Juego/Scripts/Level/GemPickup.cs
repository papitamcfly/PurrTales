using UnityEngine;

namespace PurrTales
{
    /// <summary>Gema coleccionable (10 por nivel). Flota, gira y al tomarla suma al contador de LevelSession.</summary>
    [RequireComponent(typeof(Collider2D))]
    public class GemPickup : MonoBehaviour
    {
        public string gemId = "N1-G";
        public SpriteRenderer spriteRenderer;
        public Sprite[] frames;
        public float frameDuration = 0.09f;
        public SpriteRenderer glow;
        public float bobAmplitude = 0.12f;

        Vector3 home;
        bool taken;
        float takenAt;
        float phase;

        void Awake()
        {
            GetComponent<Collider2D>().isTrigger = true;
            home = transform.position;
            phase = Random.value * 6f;
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
        }

        void Start()
        {
            if (LevelSession.HasGem(gemId)) Hide();
        }

        void Update()
        {
            if (!taken)
            {
                transform.position = home + new Vector3(0f, Mathf.Sin((Time.time + phase) * 2.5f) * bobAmplitude, 0f);
                if (frames != null && frames.Length > 0 && spriteRenderer != null)
                    spriteRenderer.sprite = frames[Mathf.FloorToInt(Time.time / frameDuration) % frames.Length];
                return;
            }
            // Animación de recogida: sube, crece y se desvanece.
            float t = (Time.time - takenAt) / 0.45f;
            if (t >= 1f) { Hide(); return; }
            transform.position = home + new Vector3(0f, t * 0.9f, 0f);
            transform.localScale = Vector3.one * (1f + t * 0.8f);
            if (spriteRenderer != null) { Color c = spriteRenderer.color; c.a = 1f - t; spriteRenderer.color = c; }
            if (glow != null) { Color g = glow.color; g.a = (1f - t) * 0.6f; glow.color = g; }
        }

        void OnTriggerEnter2D(Collider2D other)
        {
            if (taken) return;
            Rigidbody2D body = other.attachedRigidbody;
            if (body == null || body.GetComponent<PlayerDeathHandler>() == null) return;
            taken = true;
            takenAt = Time.time;
            LevelSession.CollectGem(gemId);
            GameAudio.Play("gem");
            if (LevelDirector.Instance != null && LevelDirector.Instance.hud != null)
                LevelDirector.Instance.hud.PulseGems();
        }

        void Hide()
        {
            taken = true;
            gameObject.SetActive(false);
        }
    }
}
