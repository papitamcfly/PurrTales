using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Virote en vuelo (14 u/s); al clavarse se vuelve un andamio de un sentido por 2 s.</summary>
    public class TowerBolt : TowerPiece
    {
        public int dir = 1;
        public Sprite stuckSprite;
        public int oneWayLayer;
        bool stuck;
        float stuckAt;

        void FixedUpdate()
        {
            if (stuck)
            {
                if (Time.time - stuckAt >= S.boltStuck) Destroy(gameObject);
                return;
            }
            Vector3 p = transform.position;
            p.x += dir * S.boltSpeed * Time.fixedDeltaTime;
            transform.position = p;
            Vector2 front = new Vector2(p.x + dir * 0.3f, p.y);
            Collider2D hit = Physics2D.OverlapPoint(front, TowerLevel.SolidMask);
            if (hit != null && !hit.isTrigger)
            {
                bool sticks = hit.gameObject.layer == LayerMask.NameToLayer(GameLayers.Wall) || hit.GetComponent<TowerPlank>() != null;
                if (sticks) Stick(front); else Destroy(gameObject);
                return;
            }
            if (p.x < roomRect.xMin - 2f || p.x > roomRect.xMax + 2f) { Destroy(gameObject); return; }
            PlayerDeathHandler pl = HazardUtil.LivePlayer;
            if (pl != null && HazardUtil.RectHitsPlayer(new Rect(p.x - 0.3f, p.y - 0.1f, 0.6f, 0.2f), 0f)) pl.Die();
        }

        void Stick(Vector2 front)
        {
            stuck = true;
            stuckAt = Time.time;
            GameAudio.PlayAt("bolt_stick", front);
            float face = dir > 0 ? Mathf.Floor(front.x) : Mathf.Floor(front.x) + 1f;
            float x0 = dir > 0 ? face - 0.8f : face;
            Vector3 p = transform.position;
            transform.position = new Vector3(x0 + 0.4f, p.y, p.z);
            var sr = GetComponent<SpriteRenderer>();
            if (sr != null && stuckSprite != null) sr.sprite = stuckSprite;
            // andamio de un sentido encima del virote
            gameObject.layer = oneWayLayer;
            var box = gameObject.AddComponent<BoxCollider2D>();
            box.size = new Vector2(0.8f, 0.12f);
            box.offset = new Vector2(0f, 0.04f);
            box.usedByEffector = true;
            var eff = gameObject.AddComponent<PlatformEffector2D>();
            eff.useOneWay = true;
            eff.surfaceArc = 160f;
            HazardUtil.Shake(0.03f, 0.06f);
        }

        void Update()
        {
            if (!stuck) return;
            float left = S.boltStuck - (Time.time - stuckAt);
            var sr = GetComponent<SpriteRenderer>();
            if (sr != null && left < 0.4f) sr.enabled = Mathf.Repeat(left, 0.12f) < 0.07f;
        }
    }
}
