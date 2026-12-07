using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Cráneo flotante de La Fortaleza (símbolo K).
    /// Flota con vaivén sinusoidal mirando al jugador.
    ///  - Atravesarlo con Dash: se destruye (animación Destruccion 7-10) y recarga al instante el dash con hit-stop + shake.
    ///  - Tocarlo sin Dash: mata al jugador.
    /// En la Boss Fight (Sala 19) puede tener <see cref="respawnAfterSeconds"/> > 0 para evitar softlocks si el jugador
    /// destruye un cráneo pero falla el golpe contra el Villano.
    /// </summary>
    [RequireComponent(typeof(CircleCollider2D))]
    public class FloatingSkull : MonoBehaviour, ILevelResettable
    {
        [Header("Visuales")]
        public SpriteRenderer spriteRenderer;
        [Tooltip("Cuadros de patrulla (N3_Craneo_Flotante 0-3).")]
        public Sprite[] patrolFrames;
        [Tooltip("Cuadros de ataque / alerta cuando el gato se acerca (N3_Craneo_Flotante 4-6).")]
        public Sprite[] attackFrames;
        [Tooltip("Cuadros de destrucción (N3_Craneo_Flotante 7-10).")]
        public Sprite[] defeatFrames;
        public SpriteRenderer glow;

        [Header("Movimiento y animación")]
        public float frameDuration = 0.1f;
        public float defeatFrameDuration = 0.07f;
        public float hoverAmplitude = 0.12f;
        public float hoverSpeed = 2.6f;
        [Tooltip("Distancia a la que el cráneo enciende los ojos rojos (solo visual).")]
        public float attackVisualRange = 3.2f;

        [Header("Reaparición")]
        [Tooltip("0 = solo reaparece al morir el jugador. >0 = reaparece solo tras esos segundos (Sala 19).")]
        public float respawnAfterSeconds = 0f;

        public bool Alive { get { return alive && !suppressed; } }

        CircleCollider2D col;
        Vector3 home;
        float phase;
        bool alive = true;
        bool suppressed;
        float animTimer;
        float defeatTimer;
        Transform playerT;

        void Awake()
        {
            col = GetComponent<CircleCollider2D>();
            col.isTrigger = true;
            home = transform.position;
            phase = (home.x * 0.73f + home.y * 0.41f);
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
            HazardRegistry.Register(this, "floating-skull", "CRÁNEO FLOTANTE", "TOCARLO MATA - ATRAVIÉSALO CON DASH PARA RECARGAR");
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

        void Update()
        {
            if (suppressed) return;
            float dt = Time.deltaTime;
            animTimer += dt;

            if (alive)
            {
                transform.position = home + new Vector3(0f, Mathf.Sin((Time.time + phase) * hoverSpeed) * hoverAmplitude, 0f);
                if (playerT == null && LevelDirector.Instance != null && LevelDirector.Instance.player != null)
                    playerT = LevelDirector.Instance.player.transform;

                bool playerClose = false;
                if (playerT != null)
                {
                    if (spriteRenderer != null) spriteRenderer.flipX = playerT.position.x < transform.position.x;
                    playerClose = Vector2.SqrMagnitude((Vector2)playerT.position - (Vector2)transform.position) <= attackVisualRange * attackVisualRange;
                }

                if (spriteRenderer != null)
                {
                    Sprite[] seq = playerClose && attackFrames != null && attackFrames.Length > 0 ? attackFrames : patrolFrames;
                    Sprite sp = HazardUtil.Loop(seq, animTimer, frameDuration);
                    if (sp != null) spriteRenderer.sprite = sp;
                }
            }
            else
            {
                defeatTimer += dt;
                if (spriteRenderer != null && spriteRenderer.enabled)
                {
                    Sprite sp;
                    if (HazardUtil.Once(defeatFrames, defeatTimer, defeatFrameDuration, out sp))
                    {
                        if (sp != null) spriteRenderer.sprite = sp;
                    }
                    else
                    {
                        spriteRenderer.enabled = false;
                    }
                }
                if (respawnAfterSeconds > 0f && defeatTimer >= respawnAfterSeconds)
                    Revive();
            }
        }

        void OnTriggerEnter2D(Collider2D other) { Touch(other); }
        void OnTriggerStay2D(Collider2D other) { Touch(other); }

        void Touch(Collider2D other)
        {
            if (!alive || suppressed) return;
            PlayerDeathHandler p = HazardUtil.FromCollider(other);
            if (p == null) return;

            if (HazardUtil.IsDashing(p))
            {
                Defeat(p);
            }
            else
            {
                p.Die();
            }
        }

        void Defeat(PlayerDeathHandler p)
        {
            alive = false;
            defeatTimer = 0f;
            if (col != null) col.enabled = false;
            if (glow != null) glow.enabled = false;
            HazardUtil.DashRefill(p, transform.position);
        }

        /// <summary>Revive el cráneo inmediatamente en su posición base (usado al cambiar de fase del Villano o tras respawn).</summary>
        public void Revive()
        {
            if (suppressed) return;
            alive = true;
            defeatTimer = 0f;
            transform.position = home;
            if (col != null) col.enabled = true;
            if (spriteRenderer != null)
            {
                spriteRenderer.enabled = true;
                if (patrolFrames != null && patrolFrames.Length > 0) spriteRenderer.sprite = patrolFrames[0];
            }
            if (glow != null) glow.enabled = true;
        }

        /// <summary>Desactiva o reactiva el cráneo desde el Jefe Final (al derrotarlo).</summary>
        public void SetSuppressed(bool value)
        {
            suppressed = value;
            if (suppressed)
            {
                alive = false;
                if (col != null) col.enabled = false;
                if (spriteRenderer != null) spriteRenderer.enabled = false;
                if (glow != null) glow.enabled = false;
            }
            else
            {
                Revive();
            }
        }

        public void ResetForRespawn()
        {
            suppressed = false;
            Revive();
        }
    }
}
