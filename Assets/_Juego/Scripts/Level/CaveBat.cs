using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Murciélago de las grutas. Flota en su lugar (un vaivén corto). Tocarlo mata; atravesarlo con el dash
    /// lo derrota y RECARGA el dash (estilo Celeste). Revive cuando el jugador reaparece.
    /// </summary>
    [RequireComponent(typeof(CircleCollider2D))]
    public class CaveBat : MonoBehaviour, ILevelResettable
    {
        public SpriteRenderer spriteRenderer;
        [Tooltip("Cuadros de vuelo (N1_Murcielago 0-3).")]
        public Sprite[] flyFrames;
        [Tooltip("Cuadros de golpe y desaparición (N1_Murcielago 7-10).")]
        public Sprite[] defeatFrames;
        public float frameDuration = 0.1f;
        public float hoverAmplitude = 0.1f;
        public float hoverSpeed = 2.4f;
        [Tooltip("Brillo que acompaña al murciélago (opcional).")]
        public SpriteRenderer glow;

        Vector3 home;
        bool alive = true;
        float animTimer;
        int frame;
        float defeatTime;
        float phase;
        CircleCollider2D col;
        Transform playerT;

        void Awake()
        {
            col = GetComponent<CircleCollider2D>();
            col.isTrigger = true;
            home = transform.position;
            phase = Random.value * 10f;
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
        }

        void OnEnable() { LevelSession.Register(this); }
        void OnDisable() { LevelSession.Unregister(this); }

        void Update()
        {
            animTimer += Time.deltaTime;
            if (alive)
            {
                transform.position = home + new Vector3(0f, Mathf.Sin((Time.time + phase) * hoverSpeed) * hoverAmplitude, 0f);
                if (flyFrames != null && flyFrames.Length > 0 && animTimer >= frameDuration)
                {
                    animTimer = 0f;
                    frame = (frame + 1) % flyFrames.Length;
                    spriteRenderer.sprite = flyFrames[frame];
                }
                if (playerT == null && LevelDirector.Instance != null && LevelDirector.Instance.player != null)
                    playerT = LevelDirector.Instance.player.transform;
                if (playerT != null && spriteRenderer != null) spriteRenderer.flipX = playerT.position.x < transform.position.x;
            }
            else if (spriteRenderer != null && spriteRenderer.enabled)
            {
                int i = Mathf.FloorToInt((Time.time - defeatTime) / 0.07f);
                if (defeatFrames == null || i >= defeatFrames.Length) spriteRenderer.enabled = false;
                else spriteRenderer.sprite = defeatFrames[i];
                if (glow != null) glow.enabled = false;
            }
        }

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
            else
            {
                player.Die();
            }
        }

        void Defeat()
        {
            alive = false;
            col.enabled = false;
            defeatTime = Time.time;
        }

        public void ResetForRespawn()
        {
            alive = true;
            col.enabled = true;
            transform.position = home;
            if (spriteRenderer != null)
            {
                spriteRenderer.enabled = true;
                if (flyFrames != null && flyFrames.Length > 0) spriteRenderer.sprite = flyFrames[0];
            }
            if (glow != null) glow.enabled = true;
        }
    }
}
