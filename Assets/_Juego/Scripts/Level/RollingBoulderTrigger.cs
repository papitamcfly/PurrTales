using UnityEngine;

namespace PurrTales
{
    /// <summary>Disparador de la roca rodante: al cruzarlo el jugador, la roca se libera. Se rearma al reaparecer.</summary>
    [RequireComponent(typeof(BoxCollider2D))]
    public class RollingBoulderTrigger : MonoBehaviour, ILevelResettable
    {
        public RollingBoulder boulder;

        void Awake()
        {
            BoxCollider2D box = GetComponent<BoxCollider2D>();
            box.isTrigger = true;
        }

        void OnEnable() { LevelSession.Register(this); }
        void OnDisable() { LevelSession.Unregister(this); }

        void OnTriggerStay2D(Collider2D other)
        {
            if (boulder == null) return;
            if (HazardUtil.FromCollider(other) != null) boulder.Release();
        }

        public void ResetForRespawn() { }
    }
}
