using UnityEngine;

namespace PurrTales
{
    /// <summary>Senda de Prisa: sólida solo si el gato va a ≥ 10 u/s en horizontal. El rayo de la pistola la atraviesa.</summary>
    [DefaultExecutionOrder(-50)]
    public class TowerHastePath : TowerTileRun
    {
        public Sprite[] offFrames, onFrames;
        bool inside;

        void FixedUpdate()
        {
            TowerPlayer p = TowerPlayer.Instance;
            bool fast = p != null && p.Alive && Mathf.Abs(p.body.linearVelocity.x) >= S.hasteMin - 1e-4f;
            bool overlapping = PlayerOverlaps(-0.03f);
            if (!fast && overlapping) inside = true;
            if (inside && !overlapping) inside = false;
            SetSolid(fast && !inside);
            // encima de la senda (y siendo sólida) no se frena
            TowerPlayer on;
            if (fast && !inside && PlayerStandingOnTop(out on) && on.movement.slickSurface == 0) on.movement.slickSurface = 1;
        }

        void Update()
        {
            bool on = solid != null && solid.enabled;
            SetAll(tiles, on ? Frame(onFrames, 14f) : Frame(offFrames, 5f));
        }
    }
}
