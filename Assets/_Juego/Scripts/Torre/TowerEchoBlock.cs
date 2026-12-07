using UnityEngine;

namespace PurrTales
{
    /// <summary>Bloque de Eco: cada dash del gato lo desliza 3 tiles (18 u/s) en la dirección del dash proyectada en su riel.</summary>
    public class TowerEchoBlock : TowerMover
    {
        public Vector2 a, b;
        public float stepTiles = 3f;
        public float startAlong;
        float s, target, length;
        Vector2 axis;

        protected override void Awake()
        {
            base.Awake();
            length = Vector2.Distance(a, b);
            axis = length > 0f ? (b - a) / length : Vector2.up;
        }

        protected override void OnEnable()
        {
            base.OnEnable();
            TowerLevel.Dashed += OnDash;
        }

        protected override void OnDisable()
        {
            base.OnDisable();
            TowerLevel.Dashed -= OnDash;
        }

        protected override void ResetMover()
        {
            s = target = Mathf.Clamp(startAlong, 0f, length);
        }

        protected override Vector2 Initial()
        {
            return a + axis * Mathf.Clamp(startAlong, 0f, length);
        }

        void OnDash(Vector2 d)
        {
            if (!PlayerInRoom()) return;           // solo responde a los dashes dentro de su sala
            float comp = Vector2.Dot(d, axis);
            if (Mathf.Abs(comp) <= 0.3f) return;
            float next = Mathf.Clamp(target + (comp > 0f ? 1f : -1f) * stepTiles, 0f, length);
            if (next != target) GameAudio.PlayAt("echo_slide", a + axis * s);
            target = next;
        }

        protected override Vector2 Step(float t, bool riding, float dt)
        {
            s = Mathf.MoveTowards(s, target, S.echoSpeed * dt);
            return a + axis * s;
        }
    }
}
