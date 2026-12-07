using UnityEngine;

namespace PurrTales
{
    public class TowerCounterPlatform : TowerMover
    {
        public TowerCounterweight pair;
        [Tooltip("Falso = plataforma A (baja), verdadero = B (sube).")]
        public bool sideB;

        protected override Vector2 Step(float t, bool riding, float dt)
        {
            float s = pair != null ? pair.Amount : 0f;
            return new Vector2(start.x, start.y + (sideB ? s : -s));
        }
    }
}
