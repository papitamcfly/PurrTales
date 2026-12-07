using UnityEngine;

namespace PurrTales
{
    /// <summary>Cerradura de bronce: sólida hasta que el gato llega con la Llave de Bronce.</summary>
    public class TowerLock : TowerTileRun
    {
        public Sprite[] frames;
        public bool IsOpen { get; private set; }
        float openedAt;

        protected override void OnRestart()
        {
            IsOpen = false;
            SetSolid(true);
            TintAll(tiles, Color.white);
            for (int i = 0; tiles != null && i < tiles.Length; i++) if (tiles[i] != null) tiles[i].enabled = true;
        }

        public void Open()
        {
            if (IsOpen) return;
            IsOpen = true;
            openedAt = Time.time;
            SetSolid(false);
            HazardUtil.Shake(0.06f, 0.12f);
        }

        void Update()
        {
            if (!IsOpen) { SetAll(tiles, frames[0]); return; }
            float t = Time.time - openedAt;
            Sprite s;
            bool done = !HazardUtil.Once(frames, t, 0.08f, out s);
            SetAll(tiles, s);
            if (done)
            {
                float a = Mathf.Clamp01(1f - (t - frames.Length * 0.08f) / 0.3f);
                TintAll(tiles, new Color(1f, 1f, 1f, a));
            }
        }
    }
}
