using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Ballesta: dispara un virote en cada periodo; el virote se clava en tablones y muros de enredadera (andamio de 2 s).</summary>
    public class TowerCrossbow : TowerPiece
    {
        public Vector2 cell;              // esquina inferior izquierda del tile
        public int dir = 1;
        public float period = 2.4f, offset;
        public SpriteRenderer sprite;
        public Sprite[] tenseFrames, fireFrames;
        public Sprite boltSprite, stuckSprite;
        public Material material;
        public int oneWayLayer;

        int lastK = int.MinValue;
        float firedAt = -9f;
        readonly List<TowerBolt> bolts = new List<TowerBolt>();

        protected override void OnRestart()
        {
            lastK = int.MinValue;
            for (int i = 0; i < bolts.Count; i++) if (bolts[i] != null) Destroy(bolts[i].gameObject);
            bolts.Clear();
        }

        void FixedUpdate()
        {
            float u = (T + offset) / period;
            int k = Mathf.FloorToInt(u + 1e-6f);
            if (k != lastK)
            {
                bool atBoundary = Mathf.Abs((T + offset) - k * period) < Time.fixedDeltaTime * 0.5f;
                if (lastK != int.MinValue || atBoundary) Fire();
                lastK = k;
            }
            bolts.RemoveAll(b => b == null);
        }

        void Fire()
        {
            firedAt = Time.time;
            if (PlayerInRoom()) GameAudio.PlayAt("crossbow_fire", new Vector2(cell.x + 0.5f, cell.y + 0.5f));
            var go = new GameObject("Virote");
            go.transform.SetParent(transform.parent, false);
            go.transform.position = new Vector3(cell.x + 0.5f + dir * 0.6f, cell.y + 0.5f, 0f);
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = boltSprite;
            sr.flipX = dir < 0;
            sr.sortingOrder = 9;
            if (material != null) sr.sharedMaterial = material;
            var bolt = go.AddComponent<TowerBolt>();
            bolt.dir = dir;
            bolt.stuckSprite = stuckSprite;
            bolt.roomRect = roomRect;
            bolt.oneWayLayer = oneWayLayer;
            bolts.Add(bolt);
        }

        void Update()
        {
            if (sprite == null) return;
            float since = Time.time - firedAt;
            float until = period - Mathf.Repeat(T + offset, period);
            if (since < 0.25f) SetFrame(sprite, FrameAt(fireFrames, since, 10f, false));
            else if (until < 0.4f) SetFrame(sprite, FrameAt(tenseFrames, 0.4f - until, 7.5f, false));
            else SetFrame(sprite, tenseFrames[0]);
        }
    }
}
