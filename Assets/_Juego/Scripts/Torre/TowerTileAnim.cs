using UnityEngine;

namespace PurrTales
{
    /// <summary>Anima los tiles de un tramo con una lista de cuadros (runas de impulso, brillo de escarcha).</summary>
    public class TowerTileAnim : TowerTileRun
    {
        public Sprite[] frames;
        public Sprite[] activeFrames;
        public float fps = 8f;
        [Tooltip("Runa: se enciende cuando el gato pasa encima.")]
        public bool rune;

        void Update()
        {
            bool hot = false;
            if (rune && TowerPlayer.Instance != null && TowerPlayer.Instance.RuneFlash)
            {
                Bounds b;
                hot = TowerPlayer.Instance.TryBounds(out b) && b.max.x > rect.xMin && b.min.x < rect.xMax && Mathf.Abs(b.min.y - rect.yMax) < 0.3f;
            }
            SetAll(tiles, hot && activeFrames != null && activeFrames.Length > 0 ? Frame(activeFrames, 12f) : Frame(frames, fps));
        }
    }
}
