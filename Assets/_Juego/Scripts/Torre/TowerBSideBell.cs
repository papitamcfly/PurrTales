using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Cascabel de cara B: premio de cada sala opcional (si la sala tiene campanillas, primero hay que juntarlas).</summary>
    public class TowerBSideBell : TowerPiece
    {
        public string bellId = "N2-B";
        public bool locked;
        public SpriteRenderer sprite, glow;
        public Sprite[] frames;

        Vector3 home;
        bool taken;
        float takenAt;

        void Awake() { home = transform.position; }
        void Start() { if (TowerLevel.HasBSideBell(bellId)) gameObject.SetActive(false); }

        public void Unlock() { locked = false; }

        void FixedUpdate()
        {
            if (taken || locked) return;
            if (!HazardUtil.CircleHitsPlayer(home, 0.55f)) return;
            taken = true;
            takenAt = Time.time;
            TowerLevel.CollectBSideBell(bellId);
            GameAudio.Play("bell_pickup");
            int total = TowerLevel.Instance != null ? TowerLevel.Instance.totalBSideBells : 6;
            TowerLevel.Toast("CASCABEL DE CARA B", TowerLevel.BSideBells + " / " + total, 3.5f);
            HazardUtil.Shake(0.05f, 0.1f);
        }

        void Update()
        {
            if (sprite == null) return;
            if (!taken)
            {
                transform.position = home + new Vector3(0f, Mathf.Sin(Time.time * 2.4f) * 0.12f, 0f);
                SetFrame(sprite, Frame(frames, 9f));
                sprite.color = new Color(1f, 1f, 1f, locked ? 0.35f : 1f);
                if (glow != null) glow.enabled = !locked;
                return;
            }
            float t = (Time.time - takenAt) / 0.5f;
            if (t >= 1f) { gameObject.SetActive(false); return; }
            transform.position = home + new Vector3(0f, t * 1f, 0f);
            transform.localScale = Vector3.one * (1f + t);
            sprite.color = new Color(1f, 1f, 1f, 1f - t);
        }
    }
}
