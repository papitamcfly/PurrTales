using UnityEngine;

namespace PurrTales
{
    /// <summary>Velo de Prisa: sólido salvo que lo cruces a ≥ 23 u/s (portal en caída, hyperdash, cañón, burbuja).</summary>
    public class TowerVeil : TowerTileRun
    {
        public Sprite[] frames;
        bool passing;

        void FixedUpdate()
        {
            TowerPlayer p = TowerPlayer.Instance;
            bool fast = p != null && p.Alive && p.Speed >= S.veilMin - 1e-4f;
            bool overlapping = PlayerOverlaps(-0.03f);
            if (fast) passing = true;
            else if (!overlapping && !PlayerOverlaps(0.6f)) passing = false;
            SetSolid(!passing);
            bool crossing = passing && overlapping;
            if (crossing && !wasCrossing) GameAudio.Play("veil_pass");
            wasCrossing = crossing;
        }

        bool wasCrossing;

        void Update()
        {
            SetAll(tiles, Frame(frames, 10f));
            TintAll(tiles, new Color(1f, 1f, 1f, passing ? 0.45f : 0.95f));
        }
    }
}
