using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Baba de las grutas. Caerle encima te hace rebotar y RECARGA el dash (la baba se aplasta);
    /// atravesarla con el dash también la revienta y recarga. Tocarla de lado mata. Revive al reaparecer.
    /// El pivote del objeto es la base de la baba (sobre el piso).
    /// </summary>
    [RequireComponent(typeof(BoxCollider2D))]
    public class CaveSlime : MonoBehaviour, ILevelResettable
    {
        public SpriteRenderer spriteRenderer;
        [Tooltip("Cuadros en reposo (N1_Slime 0-1, 3-4...).")]
        public Sprite[] idleFrames;
        [Tooltip("Cuadros de aplastado / desaparición (N1_Slime 7-10).")]
        public Sprite[] squashFrames;
        public float frameDuration = 0.16f;
        public float bounceSpeed = 11f;
        [Tooltip("Margen para considerar que el jugador viene desde arriba.")]
        public float topTolerance = 0.3f;

        static readonly List<CaveSlime> all = new List<CaveSlime>();
        /// <summary>Todas las babas activas de la escena.</summary>
        public static IList<CaveSlime> All { get { return all; } }

        bool alive = true;
        float animTimer;
        int frame;
        float squashTime;
        BoxCollider2D col;

        void Awake()
        {
            col = GetComponent<BoxCollider2D>();
            col.isTrigger = true;
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
        }

        void OnEnable() { LevelSession.Register(this); all.Add(this); }
        void OnDisable() { LevelSession.Unregister(this); all.Remove(this); }

        void Update()
        {
            if (spriteRenderer == null) return;
            if (alive)
            {
                animTimer += Time.deltaTime;
                if (idleFrames != null && idleFrames.Length > 0 && animTimer >= frameDuration)
                {
                    animTimer = 0f;
                    frame = (frame + 1) % idleFrames.Length;
                    spriteRenderer.sprite = idleFrames[frame];
                }
            }
            else if (spriteRenderer.enabled)
            {
                int i = Mathf.FloorToInt((Time.time - squashTime) / 0.08f);
                if (squashFrames == null || i >= squashFrames.Length) spriteRenderer.enabled = false;
                else spriteRenderer.sprite = squashFrames[i];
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
            PlayerMovement movement = body.GetComponent<PlayerMovement>();

            if (dash != null && dash.IsDashing)
            {
                Squash();
                dash.RechargeDash(true);
                if (LevelDirector.Instance != null) LevelDirector.Instance.OnEnemyDefeated(transform.position);
                return;
            }

            bool fromAbove = body.linearVelocity.y <= 0.5f && other.bounds.min.y >= col.bounds.max.y - topTolerance;
            if (fromAbove)
            {
                Squash();
                body.linearVelocity = new Vector2(body.linearVelocity.x, bounceSpeed);
                if (movement != null) movement.IsJumpRising = false;
                if (dash != null) dash.RechargeDash(true);
                if (LevelDirector.Instance != null && LevelDirector.Instance.roomCamera != null)
                    LevelDirector.Instance.roomCamera.Shake(0.06f, 0.08f);
            }
            else
            {
                player.Die();
            }
        }

        void Squash()
        {
            alive = false;
            col.enabled = false;
            squashTime = Time.time;
        }

        public void ResetForRespawn()
        {
            alive = true;
            col.enabled = true;
            if (spriteRenderer != null)
            {
                spriteRenderer.enabled = true;
                if (idleFrames != null && idleFrames.Length > 0) spriteRenderer.sprite = idleFrames[0];
            }
        }
    }
}
