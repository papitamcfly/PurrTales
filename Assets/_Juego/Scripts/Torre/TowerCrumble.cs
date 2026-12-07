using UnityEngine;

namespace PurrTales
{
    /// <summary>Piedra que se desmorona: tiembla 0.5 s al pararse encima, desaparece y vuelve a los 2.5 s si el gato no está dentro.</summary>
    public class TowerCrumble : TowerTileRun
    {
        public Sprite[] idle, shake, breakFrames, warn;

        enum State { Solid, Shake, Gone }
        State state;
        float t0;

        protected override void OnRestart()
        {
            state = State.Solid;
            SetSolid(true);
        }

        void FixedUpdate()
        {
            float now = Time.time;
            switch (state)
            {
                case State.Solid:
                    if (StandingOn()) { state = State.Shake; t0 = now; GameAudio.PlayAt("crumble_crack", rect.center); }
                    break;
                case State.Shake:
                    if (now - t0 >= S.crumbleShake) { state = State.Gone; t0 = now; SetSolid(false); GameAudio.PlayAt("crumble_break", rect.center); }
                    break;
                case State.Gone:
                    if (now - t0 >= S.crumbleGone && !PlayerOverlaps(0f)) { state = State.Solid; SetSolid(true); GameAudio.PlayAt("crumble_restore", rect.center); }
                    break;
            }
        }

        bool StandingOn()
        {
            TowerPlayer p = TowerPlayer.Instance;
            Bounds b;
            if (p == null || !p.Alive || !p.TryBounds(out b)) return false;
            if (!(p.movement.IsGrounded || p.movement.CheckGrounded())) return false;
            float feet = b.min.y;
            if (feet < rect.yMax - 0.08f || feet > rect.yMax + 0.12f) return false;
            float px0 = b.center.x - b.extents.x * 0.9f, px1 = b.center.x + b.extents.x * 0.9f;
            return px1 > rect.xMin && px0 < rect.xMax;
        }

        void Update()
        {
            float t = Time.time - t0;
            for (int i = 0; tiles != null && i < tiles.Length; i++)
            {
                SpriteRenderer sr = tiles[i];
                if (sr == null) continue;
                Sprite s;
                bool show = true;
                switch (state)
                {
                    case State.Shake:
                        s = FrameAt(shake, t, 10f, true);
                        sr.transform.localPosition = BasePos(i) + new Vector3(Mathf.Sin(Time.time * 70f + i) * 0.04f, 0f, 0f);
                        break;
                    case State.Gone:
                        float left = S.crumbleGone - t;
                        if (t < breakFrames.Length * 0.08f) s = FrameAt(breakFrames, t, 12.5f, false);
                        else if (left < 0.3f) s = FrameAt(warn, 0.3f - left, 7f, true);
                        else { s = null; show = false; }
                        sr.transform.localPosition = BasePos(i);
                        break;
                    default:
                        s = Frame(idle, 2.5f);
                        sr.transform.localPosition = BasePos(i);
                        break;
                }
                sr.enabled = show;
                if (s != null) SetFrame(sr, s);
            }
        }

        Vector3 BasePos(int i)
        {
            return new Vector3(rect.xMin + i + 0.5f - transform.position.x, rect.center.y - transform.position.y, 0f);
        }
    }
}
