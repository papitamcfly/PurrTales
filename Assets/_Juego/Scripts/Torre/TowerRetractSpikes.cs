using UnityEngine;

namespace PurrTales
{
    /// <summary>Pinchos retráctiles: r salen en el golpe de campana, t en el contragolpe (medio golpe cada uno).</summary>
    public class TowerRetractSpikes : TowerTileRun
    {
        [Tooltip("Falso = r (salen en el golpe), verdadero = t (en el contragolpe).")]
        public bool offBeat;
        public Sprite hidden, peek, glint;
        public Sprite[] outFrames;
        public BoxCollider2D hazard;

        bool Out
        {
            get
            {
                float u = Mathf.Repeat(TowerLevel.T, S.beat);
                return offBeat ? u >= S.halfBeat : u < S.halfBeat;
            }
        }

        bool wasOut;

        void FixedUpdate()
        {
            bool o = Out;
            if (hazard != null) hazard.enabled = o;
            if (o && !wasOut && PlayerInRoom()) GameAudio.PlayAt("spikes_out", rect.center);
            wasOut = o;
        }

        void Update()
        {
            float u = Mathf.Repeat(TowerLevel.T, S.beat);
            Sprite s;
            if (Out)
            {
                float since = offBeat ? u - S.halfBeat : u;
                s = since < 0.12f ? FrameAt(outFrames, since, 16f, false) : (since < 0.3f ? glint : outFrames[outFrames.Length - 1]);
            }
            else
            {
                float left = offBeat ? S.halfBeat - u : S.beat - u;
                s = left < 0.2f ? peek : hidden;
            }
            SetAll(tiles, s);
        }
    }
}
