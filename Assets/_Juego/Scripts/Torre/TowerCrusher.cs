using UnityEngine;

namespace PurrTales
{
    /// <summary>Aplastador: cae cuando el gato pasa por debajo, espera y sube lento. Su cara de arriba sirve de elevador.</summary>
    public class TowerCrusher : TowerMover
    {
        public SpriteRenderer face;
        public Sprite idle;
        public Sprite[] tellFrames, slamFrames;

        enum State { Idle, Tell, Fall, Wait, Rise }
        State state;
        float t0;
        readonly System.Collections.Generic.List<RaycastHit2D> hits = new System.Collections.Generic.List<RaycastHit2D>(6);

        protected override void ResetMover() { state = State.Idle; }

        protected override Vector2 Step(float t, bool riding, float dt)
        {
            Vector2 p = pos;
            switch (state)
            {
                case State.Idle:
                    if (PlayerBelow()) { state = State.Tell; t0 = t; GameAudio.PlayAt("crusher_tell", p); }
                    break;
                case State.Tell:
                    if (t - t0 >= S.crusherTell) state = State.Fall;
                    break;
                case State.Fall:
                {
                    float step = S.crusherFall * dt;
                    float floor = FloorDistance(step + 0.05f);
                    if (floor <= step) { p.y -= floor; state = State.Wait; t0 = t; HazardUtil.Shake(0.08f, 0.12f); GameAudio.PlayAt("crusher_slam", p); }
                    else p.y -= step;
                    break;
                }
                case State.Wait:
                    if (t - t0 >= S.crusherWait) state = State.Rise;
                    break;
                case State.Rise:
                    p.y = Mathf.Min(start.y, p.y + S.crusherRise * dt);
                    if (p.y >= start.y) state = State.Idle;
                    break;
            }
            return p;
        }

        bool PlayerBelow()
        {
            if (!PlayerInRoom()) return false;
            TowerPlayer pl = TowerPlayer.Instance;
            Bounds b;
            if (pl == null || !pl.Alive || !pl.TryBounds(out b)) return false;
            if (!(b.max.x > pos.x - 0.2f && b.min.x < pos.x + size.x + 0.2f && b.max.y <= pos.y + 0.01f)) return false;
            // columna libre entre el gato y el aplastador
            Vector2 lo = new Vector2(pos.x + 0.05f, b.max.y + 0.02f), hi = new Vector2(pos.x + size.x - 0.05f, pos.y - 0.02f);
            if (hi.y <= lo.y) return true;
            Collider2D[] cols = Physics2D.OverlapAreaAll(lo, hi, TowerLevel.SolidMask);
            for (int i = 0; i < cols.Length; i++) if (!cols[i].isTrigger && cols[i].attachedRigidbody != body) return false;
            return true;
        }

        float FloorDistance(float max)
        {
            var filter = new ContactFilter2D();
            filter.SetLayerMask(TowerLevel.SolidMask);
            filter.useTriggers = false;
            int n = body.Cast(Vector2.down, filter, hits, max);
            float d = max;
            // Solo cuenta lo que tiene una cara hacia arriba debajo: si el aplastador está pegado a una pared, el cast la
            // "toca" a distancia 0 por el costado y antes eso lo dejaba clavado arriba.
            for (int i = 0; i < n && i < hits.Count; i++)
                if (hits[i].collider != null && hits[i].normal.y > 0.5f) d = Mathf.Min(d, hits[i].distance);
            return d;
        }

        protected override void Update()
        {
            base.Update();
            if (face == null) return;
            float t = T - t0;
            switch (state)
            {
                case State.Tell: SetFrame(face, FrameAt(tellFrames, t, 12f, false)); break;
                case State.Fall: SetFrame(face, tellFrames[tellFrames.Length - 1]); break;
                case State.Wait: SetFrame(face, FrameAt(slamFrames, t, 10f, false)); break;
                default: SetFrame(face, idle); break;
            }
        }
    }
}
