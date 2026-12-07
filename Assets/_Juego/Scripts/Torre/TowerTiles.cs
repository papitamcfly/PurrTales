using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Tramo de tiles iguales de la Torre (una fila contigua o un solo tile): su rectángulo de mundo,
    /// su collider (si tiene) y un SpriteRenderer por tile para animarlos.
    /// </summary>
    public abstract class TowerTileRun : TowerPiece
    {
        [Tooltip("Rectángulo del tramo en coordenadas de mundo.")]
        public Rect rect;
        public BoxCollider2D solid;
        public SpriteRenderer[] tiles;

        protected bool PlayerOverlaps(float grow)
        {
            Bounds b;
            if (!PlayerBounds(out b)) return false;
            Rect r = new Rect(rect.xMin - grow, rect.yMin - grow, rect.width + grow * 2f, rect.height + grow * 2f);
            return Overlaps(b, r);
        }

        /// <summary>El gato está parado sobre la cara de arriba del tramo.</summary>
        protected bool PlayerStandingOnTop(out TowerPlayer p)
        {
            p = TowerPlayer.Instance;
            Bounds b;
            if (p == null || !p.Alive || !p.TryBounds(out b)) return false;
            if (b.min.y < rect.yMax - 0.12f || b.min.y > rect.yMax + 0.15f) return false;
            if (b.max.x - 0.05f <= rect.xMin || b.min.x + 0.05f >= rect.xMax) return false;
            return p.movement.IsGrounded || p.movement.CheckGrounded();
        }

        protected void SetSolid(bool on)
        {
            if (solid != null && solid.enabled != on) solid.enabled = on;
        }
    }
}
