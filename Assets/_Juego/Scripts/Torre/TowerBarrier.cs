using UnityEngine;

namespace PurrTales
{
    /// <summary>Barrera arcana: no estorba al gato, pero cruzarla borra los portales.</summary>
    public class TowerBarrier : TowerTileRun
    {
        public Sprite[] frames;
        float flashUntil;

        void FixedUpdate()
        {
            PortalManager pm = PortalManager.Instance;
            if (pm == null) return;
            bool any = (pm.BluePortal != null && pm.BluePortal.IsActive) || (pm.OrangePortal != null && pm.OrangePortal.IsActive);
            if (any && PlayerOverlaps(-0.05f))
            {
                pm.ClearAllPortals();
                flashUntil = Time.time + 0.3f;
            }
        }

        void Update()
        {
            SetAll(tiles, Frame(frames, 11f));
            float k = Time.time < flashUntil ? 1f : 0.8f;
            TintAll(tiles, new Color(1f, 1f, 1f, k));
        }
    }
}
