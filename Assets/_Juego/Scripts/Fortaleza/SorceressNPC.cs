using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// La Hechicera (símbolo H en Salas 19 y 20).
    ///  - En Sala 19 (<see cref="captive"/> = true): reproduce Idle_Cautiva (0-5) suspendida en la bóveda;
    ///    al derrotar al Villano cambia a Pidiendo_Ayuda / celebración (6-9) con halo dorado.
    ///  - En Sala 20 (<see cref="captive"/> = false): reproduce los cuadros 6-9 con halo dorado junto al altar final,
    ///    celebrando al acercarse el gato.
    /// </summary>
    public class SorceressNPC : MonoBehaviour, ILevelResettable
    {
        [Header("Visuales (Hechicera.png, 10 cuadros 32x32)")]
        public SpriteRenderer spriteRenderer;
        [Tooltip("Idle_Cautiva (0-5).")]
        public Sprite[] captiveFrames;
        [Tooltip("Pidiendo_Ayuda / Celebración (6-9).")]
        public Sprite[] helpCelebrateFrames;
        public SpriteRenderer glow;

        [Header("Estado")]
        [Tooltip("True en Sala 19 (cautiva en la bóveda); false en Sala 20 (libre junto al altar).")]
        public bool captive = true;
        public float frameDuration = 0.14f;
        public float floatAmplitude = 0.12f;
        public float floatSpeed = 2.0f;
        public float celebrateRange = 6.5f;

        static readonly Color CaptiveGlow = new Color(0.75f, 0.48f, 1f, 0.42f);
        static readonly Color RescueGlow = new Color(1f, 0.88f, 0.45f, 0.55f);

        Vector3 home;
        bool bossDefeated;
        float animTimer;
        Transform playerT;

        void Awake()
        {
            home = transform.position;
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
            ApplyGlowTint();
        }

        void OnEnable()
        {
            LevelSession.Register(this);
        }

        void OnDisable()
        {
            LevelSession.Unregister(this);
        }

        /// <summary>Notificado por VillainBoss al caer a 0 HP en Sala 19.</summary>
        public void OnBossDefeated()
        {
            bossDefeated = true;
            ApplyGlowTint();
        }

        void ApplyGlowTint()
        {
            if (glow == null) return;
            glow.color = (captive && !bossDefeated) ? CaptiveGlow : RescueGlow;
        }

        void Update()
        {
            animTimer += Time.deltaTime;
            if (playerT == null && LevelDirector.Instance != null && LevelDirector.Instance.player != null)
                playerT = LevelDirector.Instance.player.transform;

            bool celebrating = !captive || bossDefeated;
            bool playerNear = playerT != null && Vector2.SqrMagnitude((Vector2)playerT.position - (Vector2)home) <= celebrateRange * celebrateRange;

            if (captive)
            {
                float spd = bossDefeated ? floatSpeed * 1.6f : floatSpeed;
                transform.position = home + new Vector3(0f, Mathf.Sin(Time.time * spd) * floatAmplitude, 0f);
            }
            else if (playerNear)
            {
                float hop = Mathf.Abs(Mathf.Sin(Time.time * 5.5f)) * 0.14f;
                transform.position = home + new Vector3(0f, hop, 0f);
            }
            else
            {
                transform.position = home;
            }

            if (spriteRenderer != null)
            {
                Sprite[] seq = celebrating ? helpCelebrateFrames : captiveFrames;
                if (seq == null || seq.Length == 0) seq = captiveFrames;
                float fd = (celebrating && playerNear) ? frameDuration * 0.78f : frameDuration;
                Sprite sp = HazardUtil.Loop(seq, animTimer, fd);
                if (sp != null) spriteRenderer.sprite = sp;
                if (playerT != null) spriteRenderer.flipX = playerT.position.x < transform.position.x;
            }
        }

        public void ResetForRespawn()
        {
            if (captive)
            {
                bossDefeated = false;
                transform.position = home;
                ApplyGlowTint();
            }
        }
    }
}
