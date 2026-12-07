using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Superficie de campana (p): sólida siempre, pero solo acepta portales mientras suena
    /// (una campanada sí, una no). Al apagarse cierra los portales que tenga.
    /// </summary>
    public class TowerBellSurface : TowerTileRun, IPortalSurfaceFilter
    {
        public Sprite[] onFrames;
        public Sprite offSprite;
        bool wasRinging;

        public bool Ringing { get { return TowerLevel.PhaseOn(S.beat * 2f, S.beat, 0f); } }

        public bool AcceptsPortal(Vector2 normal)
        {
            return Ringing;
        }

        void FixedUpdate()
        {
            bool r = Ringing;
            if (wasRinging && !r && PortalManager.Instance != null) PortalManager.Instance.ClearPortalsOn(solid);
            wasRinging = r;
        }

        void Update()
        {
            bool r = Ringing;
            float left = TowerLevel.UntilOn(S.beat * 2f, S.beat, 0f);
            // Destello corto justo antes de encenderse.
            bool warn = !r && left < 0.25f;
            SetAll(tiles, r ? Frame(onFrames, 10f) : offSprite);
            TintAll(tiles, r ? Color.white : (warn ? new Color(0.85f, 0.85f, 1f, 1f) : new Color(0.55f, 0.55f, 0.65f, 1f)));
        }
    }
}
