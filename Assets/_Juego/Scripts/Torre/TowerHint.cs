using UnityEngine;

namespace PurrTales
{
    /// <summary>Aviso de primer encuentro de una pieza de la Torre (lo muestra LevelDirector al entrar a la sala).</summary>
    public class TowerHint : MonoBehaviour
    {
        public string key, title, body;

        void OnEnable()
        {
            if (!string.IsNullOrEmpty(key)) HazardRegistry.Register(this, key, title, body);
        }

        void OnDisable()
        {
            HazardRegistry.Unregister(this);
        }
    }
}
