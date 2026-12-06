using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Murciélago de las grutas. Flota en su lugar (un vaivén corto). Tocarlo mata; atravesarlo con el dash
    /// lo derrota y RECARGA el dash (estilo Celeste). Revive cuando el jugador reaparece.
    /// Murciélago de práctica (<see cref="practice"/>): no mata, solo empuja al gato, y revive solo
    /// a los pocos segundos para poder practicar el dash contra él las veces que haga falta.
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

        [Header("Práctica")]
        [Tooltip("Murciélago de práctica: tocarlo sin dash empuja en lugar de matar.")]
        public bool practice;
        [Tooltip("Segundos para que el murciélago de práctica vuelva a aparecer tras derribarlo.")]
        public float practiceRespawn = 1.6f;
        public float bumpSpeed = 7.5f;

        static readonly List<CaveBat> all = new List<CaveBat>();
        /// <summary>Todos los murciélagos activos de la escena.</summary>
        public static IList<CaveBat> All { get { return all; } }
        public bool Alive { get { return alive; } }

        Vector3 home;
        bool alive = true;
        float animTimer;
        int frame;
        float defeatTime;
        float phase;
        CircleCollider2D col;
        Transform playerT;
        float bumpCooldownUntil;
        float flashUntil;

        void Awake()
        {
            col = GetComponent<CircleCollider2D>();
            col.isTrigger = true;
            home = transform.position;
            phase = Random.value * 10f;
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
        }

        void OnEnable() { LevelSession.Register(this); all.Add(this); }
        void OnDisable() { LevelSession.Unregister(this); all.Remove(this); }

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
                if (spriteRenderer != null)
                    spriteRenderer.color = Time.time < flashUntil && Mathf.Repeat(Time.time * 20f, 1f) < 0.5f
                        ? new Color(1f, 1f, 1f, 0.35f) : Color.white;
            }
            else if (spriteRenderer != null && spriteRenderer.enabled)
            {
                int i = Mathf.FloorToInt((Time.time - defeatTime) / 0.07f);
                if (defeatFrames == null || i >= defeatFrames.Length) spriteRenderer.enabled = false;
                else spriteRenderer.sprite = defeatFrames[i];
                if (glow != null) glow.enabled = false;
            }
            else if (practice && Time.time - defeatTime >= practiceRespawn)
            {
                ResetForRespawn();
                flashUntil = Time.time + 0.4f;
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
            else if (practice)
            {
                Bump(body);
            }
            else
            {
                player.Die();
            }
        }

        void Bump(Rigidbody2D body)
        {
            if (Time.time < bumpCooldownUntil) return;
            bumpCooldownUntil = Time.time + 0.35f;
            flashUntil = Time.time + 0.35f;
            Vector2 away = (Vector2)body.position - (Vector2)transform.position;
            float side = Mathf.Abs(away.x) < 0.05f ? 1f : Mathf.Sign(away.x);
            float up = away.y < -0.2f ? -2f : bumpSpeed;
            body.linearVelocity = new Vector2(side * bumpSpeed, up);
            PlayerMovement movement = body.GetComponent<PlayerMovement>();
            if (movement != null) movement.IsJumpRising = false;
            if (LevelDirector.Instance != null) LevelDirector.Instance.OnPracticeBatBump();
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
            if (spriteRenderer != null) spriteRenderer.color = Color.white;
        }
    }
}
