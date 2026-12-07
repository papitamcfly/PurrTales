using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Gong de prisa: golpearlo de lado a ≥ 23 u/s (rapidez horizontal) abre las rejas rúnicas 3 campanadas.</summary>
    public class TowerGong : TowerPiece
    {
        public SpriteRenderer sprite;
        public Sprite[] waitFrames, ringFrames;
        float rangAt = -9f;
        bool slowHint;

        void FixedUpdate()
        {
            TowerPlayer p = TowerPlayer.Instance;
            Bounds b;
            if (p == null || !p.Alive || !p.TryBounds(out b) || TowerLevel.Instance == null) return;
            Vector2 c = transform.position;
            if (!Overlaps(b, new Rect(c.x - 0.5f, c.y - 0.75f, 1f, 1.5f))) return;
            if (p.HorizontalSpeed >= S.veilMin - 1e-4f)
            {
                if (Time.time - rangAt > 0.3f)
                {
                    HazardUtil.Shake(0.09f, 0.15f);
                    GameAudio.PlayAt("gong", transform.position);
                }
                rangAt = Time.time;
                TowerLevel.Instance.StrikeGong();
            }
            else if (!slowHint)
            {
                slowHint = true;
                TowerLevel.Toast("¡MÁS RÁPIDO!", "EL GONG SOLO SUENA SI LO GOLPEAS DE LADO A TODA VELOCIDAD", 3.5f);
            }
        }

        void Update()
        {
            if (sprite == null) return;
            float t = Time.time - rangAt;
            if (t < ringFrames.Length * 0.1f) SetFrame(sprite, FrameAt(ringFrames, t, 10f, false));
            else SetFrame(sprite, Frame(waitFrames, 2.5f));
        }
    }
}
