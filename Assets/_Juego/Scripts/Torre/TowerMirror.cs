using UnityEngine;

namespace PurrTales
{
    /// <summary>Espejo arcano: sólido; desvía el rayo de la pistola 90° y lo endereza con la rejilla.</summary>
    public class TowerMirror : TowerTileRun, IPortalBeamReflector
    {
        [Tooltip("'/' o '\\'")]
        public bool backslash;
        public Sprite[] frames;

        public bool Reflect(Vector2 d, out Vector2 outDir, out Vector2 pivot)
        {
            pivot = rect.center;
            if (Mathf.Abs(d.x) >= Mathf.Abs(d.y))
            {
                bool up = d.x > 0f;
                outDir = !backslash ? new Vector2(0f, up ? 1f : -1f) : new Vector2(0f, up ? -1f : 1f);
            }
            else
            {
                bool right = d.y > 0f;
                outDir = !backslash ? new Vector2(right ? 1f : -1f, 0f) : new Vector2(right ? -1f : 1f, 0f);
            }
            return true;
        }

        void Update()
        {
            SetAll(tiles, Frame(frames, 6f));
        }
    }
}
