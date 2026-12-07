using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Brasero: lanza una llamarada de largo fijo al compás (aviso de chispas 0.3 s antes).</summary>
    public class TowerBrazier : TowerPiece
    {
        public Rect flameRect;
        public float period = 2.4f, duty = 1.2f, offset;
        public SpriteRenderer flame;
        public Sprite[] flameFrames, warnFrames;
        public Sprite offSprite;

        bool On { get { return TowerLevel.PhaseOn(period, duty, offset); } }

        bool wasOn;

        void FixedUpdate()
        {
            bool on = On;
            if (on && !wasOn && PlayerInRoom()) GameAudio.PlayAt("brazier_flame", flameRect.center);
            wasOn = on;
            if (!on) return;
            PlayerDeathHandler p = HazardUtil.LivePlayer;
            if (p != null && HazardUtil.RectHitsPlayer(flameRect, 0f)) p.Die();
        }

        void Update()
        {
            if (flame == null) return;
            if (On) SetFrame(flame, Frame(flameFrames, 12.5f));
            else if (TowerLevel.UntilOn(period, duty, offset) < 0.3f) SetFrame(flame, Frame(warnFrames, 13f));
            else SetFrame(flame, offSprite);
        }
    }
}
