using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Cañón de campana: atrapa al gato y lo dispara en el siguiente medio golpe (0.6 s) a 26 u/s en su dirección fija.</summary>
    public class TowerCannon : TowerPiece
    {
        public Vector2 direction = Vector2.right;
        public SpriteRenderer sprite;
        public Sprite[] waitFrames, chargeFrames, fireFrames;

        Vector2 home;
        float readyAt;
        bool holding;
        float caughtT, firedAt = -9f;

        void Awake() { home = transform.position; }

        protected override void OnRestart()
        {
            readyAt = 0f;
            holding = false;
            firedAt = -9f;
        }

        void FixedUpdate()
        {
            TowerPlayer p = TowerPlayer.Instance;
            if (p == null || !p.Alive) { holding = false; return; }
            float t = T;
            if (holding)
            {
                int target = Mathf.FloorToInt((caughtT + S.cannonMinHold + 1e-6f) / S.halfBeat) + 1;
                if (Mathf.FloorToInt((t + 1e-6f) / S.halfBeat) >= target)
                {
                    holding = false;
                    firedAt = Time.time;
                    if (p.dash != null) p.dash.GiveCharges(1);
                    p.movement.Launch(direction.normalized * S.cannonSpeed, S.cannonFly);
                    GameAudio.PlayAt("cannon_fire", home);
                    HazardUtil.Shake(0.07f, 0.1f);
                }
                return;
            }
            Bounds b;
            if (!p.TryBounds(out b)) return;
            bool inside = Overlaps(b, new Rect(home.x - 0.5f, home.y - 0.5f, 1f, 1f));
            if (t >= readyAt && inside && !p.movement.IsCaptured)
            {
                holding = true;
                caughtT = t;
                readyAt = t + 2f;
                if (p.dash != null) p.dash.GiveCharges(1);
                p.movement.Capture(home);
                GameAudio.PlayAt("cannon_load", home);
                return;
            }
            // se recarga 0.6 s después de que el gato salió de la boca
            if (readyAt > t + S.cannonRespawn && !Overlaps(b, new Rect(home.x - 0.6f, home.y - 0.6f, 1.2f, 1.2f)))
                readyAt = t + S.cannonRespawn;
        }

        void Update()
        {
            if (sprite == null) return;
            if (holding) SetFrame(sprite, Frame(chargeFrames, 12f));
            else if (Time.time - firedAt < fireFrames.Length * 0.07f) SetFrame(sprite, FrameAt(fireFrames, Time.time - firedAt, 14f, false));
            else SetFrame(sprite, Frame(waitFrames, 6.5f));
        }
    }
}
