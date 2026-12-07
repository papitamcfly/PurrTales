using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Resorte de bronce: al caer encima lanza al gato a 18 u/s hacia arriba y le devuelve el dash.</summary>
    public class TowerSpring : TowerPiece
    {
        public Vector2 cell;
        public SpriteRenderer sprite;
        public Sprite[] frames;
        float last = -9f;

        void FixedUpdate()
        {
            if (Time.time - last < 0.2f) return;
            TowerPlayer p = TowerPlayer.Instance;
            Bounds b;
            if (p == null || !p.Alive || !p.TryBounds(out b)) return;
            if (p.body.linearVelocity.y > 0.5f) return;
            if (!Overlaps(b, new Rect(cell.x + 0.1f, cell.y, 0.8f, 0.5f))) return;
            last = Time.time;
            GameAudio.PlayAt("spring", cell + new Vector2(0.5f, 0.25f));
            if (p.dash != null)
            {
                if (p.dash.IsDashing) p.dash.CancelDash();
                p.dash.GiveCharges(1);
            }
            p.movement.EndLaunch();
            p.movement.IsJumpRising = false;
            Vector2 v = p.body.linearVelocity;
            p.body.linearVelocity = new Vector2(v.x, S.springSpeed);
            p.body.gravityScale = p.movement.baseGravityScale;
        }

        void Update()
        {
            if (sprite == null) return;
            float t = Time.time - last;
            Sprite s;
            if (HazardUtil.Once(frames, t, 0.07f, out s)) SetFrame(sprite, s);
            else SetFrame(sprite, frames[0]);
        }
    }
}
