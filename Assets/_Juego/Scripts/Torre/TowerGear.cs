using UnityEngine;

namespace PurrTales
{
    /// <summary>Engrane elevador: quieto en A; al pisarlo sale hacia B a 20 u/s, espera y vuelve lento.</summary>
    public class TowerGear : TowerMover
    {
        public Vector2 a, b;
        public Transform cog;
        public SpriteRenderer cogRenderer, sparks;
        public Sprite[] cogFrames, sparkFrames;

        enum State { Idle, Arm, Go, Pause, Back }
        State state;
        float t0;

        protected override Vector2 Initial() { return a; }
        protected override void ResetMover() { state = State.Idle; }

        protected override Vector2 Step(float t, bool riding, float dt)
        {
            Vector2 p = pos;
            Vector2 dir = (b - a).normalized;
            switch (state)
            {
                case State.Idle:
                    if (riding) { state = State.Arm; t0 = t; GameAudio.PlayAt("gear_start", p); }
                    break;
                case State.Arm:
                    if (t - t0 >= S.gearDelay) { state = State.Go; t0 = t; }
                    break;
                case State.Go:
                {
                    float step = S.gearSpeed * dt;
                    if (Vector2.Distance(p, b) <= step) { p = b; state = State.Pause; t0 = t; }
                    else p += dir * step;
                    break;
                }
                case State.Pause:
                    if (t - t0 >= S.gearPause) state = State.Back;
                    break;
                case State.Back:
                {
                    float step = S.gearReturn * dt;
                    if (Vector2.Distance(p, a) <= step) { p = a; state = State.Idle; }
                    else p -= dir * step;
                    break;
                }
            }
            return p;
        }

        protected override void Update()
        {
            base.Update();
            if (cogRenderer != null)
            {
                bool moving = state == State.Go || state == State.Back;
                float fps = state == State.Go ? 20f : (moving ? 6f : 0f);
                if (fps > 0f) SetFrame(cogRenderer, Frame(cogFrames, fps));
            }
            if (sparks != null)
            {
                bool on = state == State.Arm || (state == State.Go && T - t0 < 0.2f);
                sparks.enabled = on;
                if (on) SetFrame(sparks, Frame(sparkFrames, 16f));
            }
        }
    }
}
