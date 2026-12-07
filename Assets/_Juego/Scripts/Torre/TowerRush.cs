using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Campanillas fugaces: tocar la primera arranca el tiempo; todas a tiempo liberan el cascabel de la sala.</summary>
    public class TowerRush : TowerPiece
    {
        public Vector2[] points;
        public float limit = 3f;
        public SpriteRenderer[] bells;
        public Sprite[] floatFrames, takenFrames;
        public TowerBSideBell reward;

        bool[] got;
        float[] gotAt;
        float t0 = -1f;
        public bool Done { get; private set; }

        protected override void OnRestart()
        {
            if (Done) return;              // una vez completadas se quedan completadas
            Clear();
        }

        void Clear()
        {
            int n = points != null ? points.Length : 0;
            got = new bool[n];
            gotAt = new float[n];
            t0 = -1f;
        }

        void FixedUpdate()
        {
            if (Done || points == null) return;
            if (got == null || got.Length != points.Length) Clear();
            int count = 0;
            for (int i = 0; i < points.Length; i++)
            {
                if (!got[i] && HazardUtil.CircleHitsPlayer(points[i], S.rushRadius))
                {
                    if (t0 < 0f) t0 = Time.time;
                    got[i] = true;
                    gotAt[i] = Time.time;
                    GameAudio.Play("rush_chime");
                }
                if (got[i]) count++;
            }
            if (t0 < 0f) return;
            if (count == points.Length)
            {
                Done = true;
                GameAudio.Play("rush_done");
                TowerLevel.Toast("¡CAMPANILLAS!", (Time.time - t0).ToString("0.00") + " S - EL CASCABEL ESTÁ LIBRE", 3.5f);
                if (reward != null) reward.Unlock();
            }
            else if (Time.time - t0 > limit)
            {
                Clear();
                GameAudio.Play("rush_fail");
                TowerLevel.Toast("¡TARDE!", "TOCA TODAS LAS CAMPANILLAS EN " + limit.ToString("0.0") + " S", 2.5f);
            }
        }

        void Update()
        {
            if (bells == null) return;
            for (int i = 0; i < bells.Length; i++)
            {
                SpriteRenderer b = bells[i];
                if (b == null) continue;
                bool taken = Done || (got != null && i < got.Length && got[i]);
                if (!taken)
                {
                    b.enabled = true;
                    SetFrame(b, FrameAt(floatFrames, Time.time + i * 0.11f, 11f, true));
                    float left = t0 >= 0f ? limit - (Time.time - t0) : 9f;
                    b.color = left < 0.8f && Mathf.Repeat(left, 0.2f) < 0.1f ? new Color(1f, 0.6f, 0.6f, 1f) : Color.white;
                    continue;
                }
                float since = Done ? 9f : Time.time - gotAt[i];
                Sprite s;
                b.enabled = HazardUtil.Once(takenFrames, since, 0.05f, out s);
                if (b.enabled) SetFrame(b, s);
            }
        }
    }
}
