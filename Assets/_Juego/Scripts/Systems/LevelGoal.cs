using System;
using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace PurrTales
{
    /// <summary>
    /// Meta del nivel: al tocarla registra tiempo y muertes, guarda el progreso
    /// (desbloquea el siguiente nivel en el mapa) y regresa al mapa.
    /// </summary>
    [RequireComponent(typeof(Collider2D))]
    public class LevelGoal : MonoBehaviour
    {
        [Tooltip("Al completar, guardar progreso y volver al mapa (si la escena Mapa está en Build Settings).")]
        public bool returnToMapOnComplete = true;
        [Tooltip("Segundos de celebración antes de volver al mapa.")]
        public float returnDelay = 3.5f;
        [Tooltip("Número de nivel. 0 = deducirlo de la escena / del mapa.")]
        public int levelNumber = 0;

        public bool Reached { get; private set; }
        public float ReachedAtTime { get; private set; }
        public int DeathsAtGoal { get; private set; }
        public event Action<LevelGoal> GoalReached;

        void Awake()
        {
            Collider2D col = GetComponent<Collider2D>();
            if (col != null) col.isTrigger = true;
        }

        void OnTriggerEnter2D(Collider2D other)
        {
            if (Reached) return;
            Rigidbody2D body = other.attachedRigidbody;
            if (body == null) return;
            PlayerDeathHandler player = body.GetComponent<PlayerDeathHandler>();
            if (player == null) return;

            Reached = true;
            ReachedAtTime = Time.timeSinceLevelLoad;
            DeathsAtGoal = player.DeathCount;
            if (GoalReached != null) GoalReached(this);

            int level = ResolveLevelNumber();
            if (level > 0)
            {
                GameProgress.CompleteLevel(level, LevelSession.Gems, DeathsAtGoal, ReachedAtTime);
            }

            if (returnToMapOnComplete && LevelCatalog.CanLoad(LevelCatalog.MapScene))
                StartCoroutine(ReturnRoutine());
        }

        int ResolveLevelNumber()
        {
            if (levelNumber > 0) return levelNumber;
            if (SceneFlow.CurrentLevel > 0) return SceneFlow.CurrentLevel;
            return LevelCatalog.LevelForScene(SceneManager.GetActiveScene().name);
        }

        IEnumerator ReturnRoutine()
        {
            yield return new WaitForSecondsRealtime(returnDelay);
            SceneFlow.ReturnToMap();
        }
    }
}
