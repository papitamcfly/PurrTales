using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Armadura animada: patrulla entre dos columnas (o hace guardia quieta). Tocarla mata,
    /// salvo que la atravieses con dash por la espalda: cae y te devuelve el dash.
    /// </summary>
    public class TowerArmor : TowerPiece
    {
        public float startX, minX, maxX, feetY;
        public int startFacing = 1;
        public SpriteRenderer sprite;
        public Sprite[] patrolFrames, turnFrames, defeatFrames;
        public float width = 0.9f, height = 1.5f;

        float x;
        int facing;
        bool turning, alive;
        float turnUntil, defeatedAt;

        protected override void OnEnable()
        {
            base.OnEnable();
            OnRestart();
        }

        protected override void OnRestart()
        {
            x = startX;
            facing = startFacing;
            turning = false;
            turnUntil = -1f;
            alive = true;
            if (sprite != null) { sprite.enabled = true; sprite.color = Color.white; }
        }

        void FixedUpdate()
        {
            if (!alive) return;
            float t = T;
            if (maxX - minX >= 0.01f && t >= turnUntil)
            {
                if (turning) { turning = false; facing = -facing; }
                float nx = x + facing * S.armorSpeed * Time.fixedDeltaTime;
                if (nx <= minX || nx >= maxX)
                {
                    nx = Mathf.Clamp(nx, minX, maxX);
                    turning = true;
                    turnUntil = t + S.armorTurn;
                }
                x = nx;
            }
            transform.position = new Vector3(x, feetY, transform.position.z);

            TowerPlayer p = TowerPlayer.Instance;
            Bounds b;
            if (p == null || !p.Alive || !p.TryBounds(out b)) return;
            Rect r = new Rect(x - width * 0.5f, feetY, width, height);
            if (!Overlaps(b, r)) return;
            bool behind = (b.center.x - x) * facing < 0f;
            if (p.dash != null && p.dash.IsDashing && behind)
            {
                alive = false;
                defeatedAt = Time.time;
                p.dash.GiveCharges(1);
                GameAudio.PlayAt("armor_defeat", transform.position);
                if (LevelDirector.Instance != null) LevelDirector.Instance.OnEnemyDefeated(transform.position);
            }
            else p.death.Die();
        }

        void Update()
        {
            if (sprite == null) return;
            if (!alive)
            {
                float t = Time.time - defeatedAt;
                Sprite s;
                if (HazardUtil.Once(defeatFrames, t, 0.1f, out s)) SetFrame(sprite, s);
                else sprite.color = new Color(1f, 1f, 1f, Mathf.Clamp01(1f - (t - defeatFrames.Length * 0.1f) / 0.4f));
                return;
            }
            sprite.flipX = facing < 0;
            if (turning) SetFrame(sprite, FrameAt(turnFrames, S.armorTurn - (turnUntil - T), 10f, false));
            else if (maxX - minX < 0.01f) SetFrame(sprite, Frame(patrolFrames, 3f));
            else SetFrame(sprite, Frame(patrolFrames, 7f));
        }
    }
}
