using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Llave de bronce: al tocarla sigue al gato (también por los portales) y abre las cerraduras al llegar a ellas.</summary>
    public class TowerKey : TowerPiece
    {
        public SpriteRenderer sprite;
        public Sprite[] frames;
        public TowerLock[] locks;

        Vector3 home;
        bool held, used;

        void Awake() { home = transform.position; }

        protected override void OnRestart()
        {
            held = false;
            used = false;
            transform.position = home;
            if (sprite != null) { sprite.enabled = true; sprite.color = Color.white; }
        }

        void FixedUpdate()
        {
            if (used) return;
            TowerPlayer p = TowerPlayer.Instance;
            Bounds b;
            if (p == null || !p.Alive || !p.TryBounds(out b)) return;
            Vector2 c = b.center;
            if (!held)
            {
                if (Vector2.Distance(c, transform.position) <= S.keyRadius)
                {
                    held = true;
                    GameAudio.Play("key_pickup");
                    TowerLevel.Toast("LLAVE DE BRONCE", "LLÉVALA HASTA LA CERRADURA", 3f);
                }
                return;
            }
            Vector2 target = new Vector2(c.x - p.movement.FacingDirection * 0.8f, c.y + 0.5f);
            Vector2 cur = transform.position;
            cur = Vector2.Distance(cur, target) > 8f ? target : cur + (target - cur) * 0.25f;
            transform.position = new Vector3(cur.x, cur.y, transform.position.z);

            if (locks == null) return;
            Rect grown = new Rect(b.min.x - 0.3f, b.min.y - 0.3f, b.size.x + 0.6f, b.size.y + 0.6f);
            for (int i = 0; i < locks.Length; i++)
            {
                TowerLock l = locks[i];
                if (l == null || l.IsOpen || !grown.Overlaps(l.rect)) continue;
                for (int j = 0; j < locks.Length; j++) if (locks[j] != null) locks[j].Open();
                used = true;
                GameAudio.Play("lock_open");
                if (sprite != null) sprite.enabled = false;
                break;
            }
        }

        void Update()
        {
            if (sprite == null) return;
            if (!held) transform.position = home + new Vector3(0f, Mathf.Sin(Time.time * 2.6f) * 0.1f, 0f);
            SetFrame(sprite, Frame(frames, 8f));
        }
    }
}
