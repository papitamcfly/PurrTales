using UnityEngine;

namespace PurrTales
{
    /// <summary>Cascabel Arcano: al tomarlo se activa la pistola de portales (sala 10).</summary>
    [RequireComponent(typeof(Collider2D))]
    public class ArcaneBellPickup : MonoBehaviour
    {
        public SpriteRenderer spriteRenderer;
        public Sprite[] frames;
        public float frameDuration = 0.1f;
        public SpriteRenderer glow;

        Vector3 home;
        bool taken;
        float takenAt;

        void Awake()
        {
            GetComponent<Collider2D>().isTrigger = true;
            home = transform.position;
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
        }

        void Start()
        {
            if (LevelDirector.Instance != null && LevelDirector.Instance.portalGun != null && LevelDirector.Instance.portalGun.unlocked)
                gameObject.SetActive(false);
        }

        void Update()
        {
            if (!taken)
            {
                transform.position = home + new Vector3(0f, Mathf.Sin(Time.time * 2f) * 0.15f, 0f);
                if (frames != null && frames.Length > 0 && spriteRenderer != null)
                    spriteRenderer.sprite = frames[Mathf.FloorToInt(Time.time / frameDuration) % frames.Length];
                return;
            }
            float t = (Time.time - takenAt) / 0.6f;
            if (t >= 1f) { gameObject.SetActive(false); return; }
            transform.localScale = Vector3.one * (1f + t * 1.5f);
            if (spriteRenderer != null) { Color c = spriteRenderer.color; c.a = 1f - t; spriteRenderer.color = c; }
            if (glow != null) { Color g = glow.color; g.a = (1f - t); glow.color = g; glow.transform.localScale = Vector3.one * (2f + t * 4f); }
        }

        void OnTriggerEnter2D(Collider2D other)
        {
            if (taken) return;
            Rigidbody2D body = other.attachedRigidbody;
            if (body == null || body.GetComponent<PlayerDeathHandler>() == null) return;
            taken = true;
            takenAt = Time.time;
            GameAudio.Play("bell_pickup");
            if (LevelDirector.Instance != null)
            {
                LevelDirector.Instance.UnlockPortalGun();
                LevelDirector.Instance.OnEnemyDefeated(transform.position);
            }
        }
    }
}
