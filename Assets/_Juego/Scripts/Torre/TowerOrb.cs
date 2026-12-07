using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Orbe de éter: devuelve el dash (el doble deja 2); se rompe y vuelve a los 2.5 s.</summary>
    public class TowerOrb : TowerPiece
    {
        public int charges = 1;
        public SpriteRenderer sprite;
        public Sprite[] floatFrames, breakFrames;
        public Sprite ghost;
        public SpriteRenderer glow;

        bool ready = true;
        float takenAt;
        Vector3 home;

        void Awake() { home = transform.position; }
        protected override void OnRestart() { ready = true; }

        void FixedUpdate()
        {
            if (!ready)
            {
                if (Time.time - takenAt >= S.orbRespawn)
                {
                    ready = true;
                    if (PlayerInRoom()) GameAudio.PlayAt("orb_restore", home);
                }
                return;
            }
            TowerPlayer p = TowerPlayer.Instance;
            if (p == null || !p.Alive || p.dash == null) return;
            if (!HazardUtil.CircleHitsPlayer(home, S.orbRadius)) return;
            if (p.dash.Charges >= charges) return;
            p.dash.GiveCharges(charges);
            ready = false;
            takenAt = Time.time;
            GameAudio.PlayAt("orb_break", home);
        }

        void Update()
        {
            if (sprite == null) return;
            if (ready)
            {
                transform.position = home + new Vector3(0f, Mathf.Sin(Time.time * 3f + home.x) * 0.08f, 0f);
                SetFrame(sprite, Frame(floatFrames, 10f));
                sprite.color = Color.white;
                if (glow != null) glow.enabled = true;
                return;
            }
            float t = Time.time - takenAt;
            Sprite s;
            if (HazardUtil.Once(breakFrames, t, 0.065f, out s)) SetFrame(sprite, s);
            else SetFrame(sprite, ghost);
            sprite.color = new Color(1f, 1f, 1f, t < 0.26f ? 1f : 0.45f);
            if (glow != null) glow.enabled = false;
        }
    }
}
