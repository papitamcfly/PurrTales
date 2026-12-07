using UnityEngine;

namespace PurrTales
{
    /// <summary>Escarcha lunar: mientras el gato está parado encima, el piso casi no tiene fricción.</summary>
    [DefaultExecutionOrder(-50)]
    public class TowerFrost : TowerTileRun
    {
        void FixedUpdate()
        {
            TowerPlayer p;
            if (PlayerStandingOnTop(out p)) p.movement.slickSurface = 2;
        }
    }
}
