using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Burbuja de éter: atrapa al gato 0.2 s; sale disparado a 24 u/s hacia donde apunte (8 direcciones), sin gravedad 0.3 s.</summary>
    public class TowerBubble : TowerPiece
    {
        public SpriteRenderer sprite;
        public Sprite[] floatFrames, catchFrames, popFrames, returnFrames;
        public SpriteRenderer arrow;

        Vector2 home;
        float readyAt;
        bool holding;
        float caughtAt, poppedAt = -9f;

        void Awake() { home = transform.position; }

        protected override void OnRestart()
        {
            readyAt = 0f;
            holding = false;
            poppedAt = -9f;
        }

        void FixedUpdate()
        {
            TowerPlayer p = TowerPlayer.Instance;
            if (p == null || !p.Alive) { holding = false; return; }
            if (holding)
            {
                if (Time.time - caughtAt >= S.bubbleHold - 1e-4f)
                {
                    holding = false;
                    poppedAt = Time.time;
                    Vector2 d = p.dash != null ? p.dash.AimDirection() : Vector2.right;
                    if (d.sqrMagnitude < 0.01f) d = new Vector2(p.movement.FacingDirection, 0f);
                    if (p.dash != null) p.dash.GiveCharges(1);
                    p.movement.Launch(d.normalized * S.bubbleSpeed, S.bubbleFly);
                    GameAudio.PlayAt("bubble_pop", home);
                }
                return;
            }
            if (Time.time < readyAt || p.movement.IsCaptured) return;
            if (!HazardUtil.CircleHitsPlayer(home, S.bubbleRadius)) return;
            holding = true;
            caughtAt = Time.time;
            readyAt = Time.time + S.bubbleHold + S.bubbleRespawn;
            if (p.dash != null) p.dash.GiveCharges(1);
            p.movement.Capture(home);
            GameAudio.PlayAt("bubble_catch", home);
        }

        void Update()
        {
            if (sprite == null) return;
            bool show = true;
            float now = Time.time;
            if (holding) SetFrame(sprite, FrameAt(catchFrames, now - caughtAt, 20f, false));
            else if (now - poppedAt < popFrames.Length * 0.05f) SetFrame(sprite, FrameAt(popFrames, now - poppedAt, 20f, false));
            else if (now < readyAt)
            {
                float left = readyAt - now;
                show = left < 0.3f;
                if (show) SetFrame(sprite, FrameAt(returnFrames, 0.3f - left, 10f, false));
            }
            else
            {
                SetFrame(sprite, Frame(floatFrames, 8f));
                sprite.transform.position = (Vector3)home + new Vector3(0f, Mathf.Sin(now * 2.2f + home.x) * 0.06f, 0f);
            }
            sprite.enabled = show;
            if (arrow != null)
            {
                arrow.enabled = holding;
                TowerPlayer p = TowerPlayer.Instance;
                if (holding && p != null && p.dash != null)
                {
                    Vector2 d = p.dash.AimDirection();
                    arrow.transform.position = (Vector3)(home + d.normalized * 0.9f);
                    arrow.transform.rotation = Quaternion.Euler(0f, 0f, Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg);
                }
            }
        }
    }
}
