using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Bloque de campana azul (u) o naranja (n): cada dash del gato alterna cuál color es sólido.
    /// Al entrar a la sala el azul es el sólido. El que se acaba de encender espera a que el gato salga de él.
    /// </summary>
    public class TowerBellBlock : TowerTileRun
    {
        [Tooltip("0 = azul (u), 1 = naranja (n).")]
        public int color;
        public Sprite solidSprite, offSprite;
        public Sprite[] flashFrames;

        bool waiting;
        bool wasActive;
        float flashAt = -9f;

        protected override void OnEnable()
        {
            base.OnEnable();
            TowerLevel.Dashed += OnDash;
        }

        protected override void OnDisable()
        {
            base.OnDisable();
            TowerLevel.Dashed -= OnDash;
        }

        bool Active { get { return TowerLevel.Instance != null && TowerLevel.Instance.Bell == color; } }

        void OnDash(Vector2 dir)
        {
            // TowerLevel ya cambió la campana: si este bloque se acaba de encender y el gato está dentro, espera.
            if (Active) waiting = PlayerOverlaps(-0.02f);
            flashAt = Time.time;
            if (PlayerInRoom()) GameAudio.Play("bell_block");
        }

        protected override void OnRestart()
        {
            waiting = false;
            flashAt = -9f;
        }

        void FixedUpdate()
        {
            bool active = Active;
            if (waiting && !PlayerOverlaps(-0.02f)) waiting = false;
            SetSolid(active && !waiting);
            if (active != wasActive) { wasActive = active; flashAt = Time.time; }
        }

        void Update()
        {
            bool on = solid != null && solid.enabled;
            Sprite s = on ? solidSprite : offSprite;
            float since = Time.time - flashAt;
            if (on && flashFrames != null && flashFrames.Length > 0 && since < 0.24f) s = FrameAt(flashFrames, since, 12.5f, false);
            SetAll(tiles, s);
            TintAll(tiles, new Color(1f, 1f, 1f, on ? 1f : (waiting ? 0.75f : 0.55f)));
        }
    }
}
