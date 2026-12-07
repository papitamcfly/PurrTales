using UnityEngine;

namespace PurrTales
{
    /// <summary>Plataforma en riel: recorre su ruta con el reloj de la sala.</summary>
    public class TowerRail : TowerMover
    {
        public Vector2[] points;          // esquinas inferiores izquierdas
        public float speed = 3f, pause = 0.3f, offset;
        public bool loop;

        protected override Vector2 Initial()
        {
            return TowerLevel.PathPos(points, speed, offset, pause, loop);
        }

        protected override Vector2 Step(float t, bool riding, float dt)
        {
            return TowerLevel.PathPos(points, speed, t + dt + offset, pause, loop);
        }
    }
}
