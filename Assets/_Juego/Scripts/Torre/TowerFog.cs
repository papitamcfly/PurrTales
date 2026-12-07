using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Niebla Maldita: sube desde una fila a velocidad fija tras una pausa; tocarla mata.</summary>
    public class TowerFog : TowerPiece
    {
        public float startY, speed = 2.5f, delay;
        public float bottomY;
        public SpriteRenderer edge, body;
        public Sprite[] edgeFrames;

        public float Level { get { return startY + speed * Mathf.Max(0f, T - delay); } }

        void FixedUpdate()
        {
            if (!PlayerInRoom()) return;           // la niebla solo existe en su sala
            Bounds b;
            if (!HazardUtil.TryPlayerBounds(out b)) return;
            if (b.min.y < Level) HazardUtil.LivePlayer.Die();
        }

        void Update()
        {
            float y = Level;
            // susurro de la niebla: crece mientras más cerca esté de los pies del gato
            Vector2 cat;
            if (PlayerInRoom() && HazardUtil.TryPlayerPosition(out cat))
                GameAudio.RequestLoop("fog_loop", Mathf.Lerp(0.15f, 0.75f, Mathf.Clamp01(1f - (cat.y - y) / 10f)));
            if (edge != null)
            {
                Vector3 p = edge.transform.position;
                edge.transform.position = new Vector3(p.x, y + 0.25f, p.z);
                Sprite s = Frame(edgeFrames, 8f);
                if (s != null && edge.sprite != s) HazardUtil.SetTiled(edge, s, edge.size);
            }
            if (body != null)
            {
                float h = Mathf.Max(0.01f, y - bottomY);
                body.size = new Vector2(body.size.x, h);
                Vector3 p = body.transform.position;
                body.transform.position = new Vector3(p.x, bottomY + h * 0.5f, p.z);
            }
        }
    }
}
