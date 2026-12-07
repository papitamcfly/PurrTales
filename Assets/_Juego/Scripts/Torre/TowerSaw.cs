using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Sierra en riel: recorre su ruta (radio 0.7) y mata al tocarla.</summary>
    public class TowerSaw : TowerPiece
    {
        public Vector2[] points;
        public float speed = 4f, pause, offset, radius = 0.7f;
        public bool loop;
        public SpriteRenderer sprite;
        public Sprite[] spinFrames, sparkFrames;
        public SpriteRenderer sparks;

        Vector2 Pos { get { return TowerLevel.PathPos(points, speed, T + offset, pause, loop); } }

        void FixedUpdate()
        {
            PlayerDeathHandler p = HazardUtil.LivePlayer;
            if (p != null && HazardUtil.CircleHitsPlayer(Pos, radius)) p.Die();
        }

        void Update()
        {
            Vector2 q = Pos;
            transform.position = new Vector3(q.x, q.y, transform.position.z);
            SetFrame(sprite, Frame(spinFrames, 20f));
            if (sparks != null)
            {
                bool atEnd = false;
                for (int i = 0; points != null && i < points.Length; i++) if (Vector2.Distance(points[i], q) < 0.15f) atEnd = true;
                sparks.enabled = atEnd;
                if (atEnd) SetFrame(sparks, Frame(sparkFrames, 16f));
            }
        }
    }
}
