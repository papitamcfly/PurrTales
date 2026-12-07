using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Zona de levedad: gravedad × 0.35 y caída máxima 8 u/s (lo aplica TowerPlayer).</summary>
    public class TowerLowGravity : TowerPiece
    {
        public static readonly List<TowerLowGravity> All = new List<TowerLowGravity>();
        public Rect rect;
        public SpriteRenderer[] motes;
        public Sprite[] moteFrames;
        public SpriteRenderer[] border;
        public Sprite[] borderFrames;

        protected override void OnEnable() { base.OnEnable(); All.Add(this); }
        protected override void OnDisable() { base.OnDisable(); All.Remove(this); }

        void Update()
        {
            SetAll(border, Frame(borderFrames, 8f));
            if (motes == null) return;
            for (int i = 0; i < motes.Length; i++)
            {
                SpriteRenderer m = motes[i];
                if (m == null) continue;
                float seed = i * 0.6180339f;
                float k = Mathf.Repeat(seed + Time.time * 0.08f, 1f);
                float x = rect.xMin + Mathf.Repeat(seed * 7.13f, 1f) * rect.width + Mathf.Sin(Time.time * 0.9f + i) * 0.3f;
                m.transform.position = new Vector3(x, rect.yMin + k * rect.height, 0f);
                m.color = new Color(1f, 1f, 1f, 0.6f * Mathf.Sin(k * Mathf.PI));
                SetFrame(m, FrameAt(moteFrames, Time.time + i * 0.17f, 6f, true));
            }
        }
    }
}
