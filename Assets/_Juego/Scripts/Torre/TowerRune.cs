using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Runa de impulso: al pararse encima lanza al gato a 16 u/s en su dirección y sostiene esa velocidad
    /// 0.45 s sin frenar en el piso (salvo que presione al lado contrario). Las flechas se encienden al activarse.
    /// </summary>
    [DefaultExecutionOrder(-50)]
    public class TowerRune : TowerTileRun
    {
        [Tooltip("1 = derecha ')', -1 = izquierda '('.")]
        public int dir = 1;
        public Sprite[] frames, activeFrames;
        float hotUntil;

        void FixedUpdate()
        {
            TowerPlayer p = TowerPlayer.Instance;
            Bounds b;
            if (p == null || !p.Alive || !p.TryBounds(out b)) return;
            if (p.dash != null && p.dash.IsDashing) return;
            if (p.movement.IsCaptured) return;
            if (b.min.y < rect.yMax - 0.12f || b.min.y > rect.yMax + 0.15f) return;
            if (b.max.x - 0.05f <= rect.xMin || b.min.x + 0.05f >= rect.xMax) return;
            if (!(p.movement.IsGrounded || p.movement.CheckGrounded())) return;
            float vx = p.body.linearVelocity.x;
            if (vx * dir < S.runeSpeed - 2f) HazardUtil.Shake(0.04f, 0.08f);
            p.movement.Boost(dir, S.runeSpeed, S.runeKeep);
            hotUntil = Time.time + 0.25f;
        }

        void Update()
        {
            bool hot = Time.time < hotUntil && activeFrames != null && activeFrames.Length > 0;
            SetAll(tiles, hot ? Frame(activeFrames, 12f) : Frame(frames, 9f));
        }
    }
}
