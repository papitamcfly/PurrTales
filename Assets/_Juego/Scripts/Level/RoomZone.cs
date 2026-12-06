using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Una sala (pantalla) del nivel estilo Celeste. Su trigger cubre toda la sala; cuando el centro
    /// del jugador entra, LevelDirector la vuelve la sala actual (cámara, respawn y título).
    /// </summary>
    [RequireComponent(typeof(BoxCollider2D))]
    public class RoomZone : MonoBehaviour
    {
        public string roomId = "01";
        public string roomName = "Sala";
        public string zoneLetter = "A";
        public string zoneName = "La Entrada";
        public string kind = "Agilidad";
        public int index;
        [Tooltip("Rectángulo de la sala en coordenadas de mundo (la cámara no sale de aquí).")]
        public Rect bounds;
        [Tooltip("Respawn al entrar a la sala (el checkpoint más cercano a la entrada).")]
        public Checkpoint entryCheckpoint;
        [Tooltip("Color de las motas de luz y del brillo ambiental en esta sala.")]
        public Color ambientColor = new Color(0.55f, 0.95f, 1f, 1f);

        void Awake()
        {
            BoxCollider2D box = GetComponent<BoxCollider2D>();
            box.isTrigger = true;
        }

        void OnTriggerStay2D(Collider2D other)
        {
            if (LevelDirector.Instance == null) return;
            Rigidbody2D body = other.attachedRigidbody;
            if (body == null) return;
            PlayerDeathHandler player = body.GetComponent<PlayerDeathHandler>();
            if (player == null || player.IsDead) return;
            if (!bounds.Contains(other.bounds.center)) return;
            LevelDirector.Instance.EnterRoom(this, false);
        }

        public bool Contains(Vector2 point)
        {
            return bounds.Contains(point);
        }

        void OnDrawGizmos()
        {
            Gizmos.color = new Color(1f, 0.95f, 0.6f, 0.35f);
            Gizmos.DrawWireCube(bounds.center, bounds.size);
        }
    }
}
