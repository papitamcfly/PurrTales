using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Corriente de viento: empuja al gato dentro de su rectángulo (siempre o al compás).</summary>
    public class TowerWind : TowerPiece
    {
        public static readonly List<TowerWind> All = new List<TowerWind>();

        public Rect rect;
        public Vector2Int direction;
        public float speed = 10f, period = 1f, duty = 1f, offset;
        public Transform[] streaks;
        public SpriteRenderer[] streakRenderers;

        public bool Active { get { return TowerLevel.PhaseOn(period, duty, offset); } }
        float[] phase;

        protected override void OnEnable() { base.OnEnable(); All.Add(this); }
        protected override void OnDisable() { base.OnDisable(); All.Remove(this); }

        void Update()
        {
            // ráfaga: fuerte dentro de la corriente, se apaga a 6 tiles de ella; suave cuando está en reposo
            Vector2 cat;
            if (PlayerInRoom() && HazardUtil.TryPlayerPosition(out cat))
            {
                float dx = Mathf.Max(0f, Mathf.Max(rect.xMin - cat.x, cat.x - rect.xMax));
                float dy = Mathf.Max(0f, Mathf.Max(rect.yMin - cat.y, cat.y - rect.yMax));
                float near = 1f - Mathf.Sqrt(dx * dx + dy * dy) / 6f;
                if (near > 0f) GameAudio.RequestLoop("wind_loop", near * (Active ? 0.75f : 0.15f));
            }
            if (streaks == null) return;
            if (phase == null || phase.Length != streaks.Length)
            {
                phase = new float[streaks.Length];
                for (int i = 0; i < phase.Length; i++) phase[i] = Random.value;
            }
            bool on = Active;
            bool vertical = direction.y != 0;
            float span = vertical ? rect.height : rect.width;
            for (int i = 0; i < streaks.Length; i++)
            {
                if (streaks[i] == null) continue;
                phase[i] = Mathf.Repeat(phase[i] + Time.deltaTime * (on ? speed * 1.4f : speed * 0.25f) / Mathf.Max(1f, span), 1f);
                float lane = (i + 0.5f) / streaks.Length;
                float along = direction.x < 0 || direction.y < 0 ? 1f - phase[i] : phase[i];
                Vector2 q = vertical
                    ? new Vector2(rect.xMin + lane * rect.width, rect.yMin + along * rect.height)
                    : new Vector2(rect.xMin + along * rect.width, rect.yMin + Mathf.Repeat(lane + i * 0.37f, 1f) * rect.height);
                streaks[i].position = new Vector3(q.x, q.y, 0f);
                if (streakRenderers != null && i < streakRenderers.Length && streakRenderers[i] != null)
                {
                    float edgeFade = Mathf.Sin(phase[i] * Mathf.PI);
                    streakRenderers[i].color = new Color(0.85f, 0.95f, 1f, (on ? 0.55f : 0.12f) * edgeFade);
                }
            }
        }
    }
}
