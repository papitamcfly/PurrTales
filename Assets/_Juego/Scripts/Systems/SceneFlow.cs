using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace PurrTales
{
    /// <summary>
    /// Cambio de escenas con la transición de patita (UI_Transicion_Pata) y pantalla de carga.
    /// Se crea sola la primera vez que se usa y persiste entre escenas.
    ///
    /// Uso:
    ///   SceneFlow.LoadScene(LevelCatalog.MapScene);
    ///   SceneFlow.EnterLevel(1);
    ///   SceneFlow.ReturnToMap();
    ///
    /// En una escena de nivel, Esc (o Select del gamepad) regresa al mapa.
    /// </summary>
    public class SceneFlow : MonoBehaviour
    {
        const string SettingsResource = "PurrTalesSceneFlow";

        static SceneFlow instance;

        /// <summary>Nivel en juego (0 = ninguno). Lo fija EnterLevel o se deduce de la escena activa.</summary>
        public static int CurrentLevel { get; set; }
        public static bool IsTransitioning { get { return instance != null && instance.busy; } }

        public static SceneFlow Instance
        {
            get
            {
                if (instance == null) Create();
                return instance;
            }
        }

        SceneFlowSettings settings;
        Image overlay;
        bool busy;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Bootstrap()
        {
            // Si se da Play directo en una escena de nivel, deducir el nivel y habilitar Esc -> mapa.
            int level = LevelCatalog.LevelForScene(SceneManager.GetActiveScene().name);
            if (level > 0)
            {
                CurrentLevel = level;
                if (instance == null) Create();
            }
        }

        static void Create()
        {
            var go = new GameObject("SceneFlow");
            DontDestroyOnLoad(go);
            instance = go.AddComponent<SceneFlow>();
            instance.Init();
        }

        void Init()
        {
            settings = Resources.Load<SceneFlowSettings>(SettingsResource);

            var canvas = gameObject.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 1000;

            var imgGo = new GameObject("Overlay");
            imgGo.transform.SetParent(transform, false);
            overlay = imgGo.AddComponent<Image>();
            overlay.raycastTarget = false;
            overlay.preserveAspect = false;
            RectTransform rt = overlay.rectTransform;
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.offsetMin = Vector2.zero;
            rt.offsetMax = Vector2.zero;
            overlay.enabled = false;
        }

        void Update()
        {
            if (busy || CurrentLevel <= 0) return;
            if (PauseMenu.Exists) return;          // en los niveles Esc abre la pausa (que tiene "volver al mapa")
            if (LevelCatalog.LevelForScene(SceneManager.GetActiveScene().name) <= 0) return;

            bool back = (Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame) ||
                        (Gamepad.current != null && Gamepad.current.selectButton.wasPressedThisFrame);
            if (back && LevelCatalog.CanLoad(LevelCatalog.MapScene)) ReturnToMap();
        }

        // ------------------------------------------------------------------ API

        public static void LoadScene(string sceneName)
        {
            if (!LevelCatalog.CanLoad(sceneName))
            {
                Debug.LogWarning("[PurrTales] La escena '" + sceneName + "' no está en Build Settings.");
                return;
            }
            Instance.StartLoad(sceneName);
        }

        /// <summary>Entra al nivel indicado (escena definitiva o temporal). Devuelve false si no existe.</summary>
        public static bool EnterLevel(int level)
        {
            string scene = LevelCatalog.ResolveScene(level);
            if (scene == null)
            {
                Debug.LogWarning("[PurrTales] El nivel " + level + " todavía no tiene escena.");
                return false;
            }
            CurrentLevel = level;
            GameProgress.LastMapNode = level;
            PlayerPrefs.Save();
            LoadScene(scene);
            return true;
        }

        public static void ReturnToMap()
        {
            CurrentLevel = 0;
            LoadScene(LevelCatalog.MapScene);
        }

        public static void ReturnToMainMenu()
        {
            CurrentLevel = 0;
            LoadScene(LevelCatalog.MainMenuScene);
        }

        // ------------------------------------------------------------- Interno

        void StartLoad(string sceneName)
        {
            if (busy) return;
            StartCoroutine(LoadRoutine(sceneName));
        }

        IEnumerator LoadRoutine(string sceneName)
        {
            busy = true;
            overlay.enabled = true;
            overlay.color = Color.white;
            GameAudio.Play("transition");

            bool hasPaw = settings != null && settings.closeFrames != null && settings.closeFrames.Length > 0;

            if (hasPaw) yield return PlayFrames(settings.closeFrames, settings.closeDurations, 0.04f);
            else yield return Fade(0f, 1f, 0.2f);

            AsyncOperation op = SceneManager.LoadSceneAsync(sceneName);
            float t = 0f;
            float loadingShownAt = -1f;
            int frame = 0;
            float frameTimer = 0f;
            bool hasLoading = settings != null && settings.loadingFrames != null && settings.loadingFrames.Length > 0;

            while (!op.isDone)
            {
                t += Time.unscaledDeltaTime;
                if (hasLoading && t >= settings.showLoadingAfter)
                {
                    if (loadingShownAt < 0f) loadingShownAt = t;
                    frameTimer += Time.unscaledDeltaTime;
                    if (frameTimer >= settings.loadingFrameDuration)
                    {
                        frameTimer = 0f;
                        frame = (frame + 1) % settings.loadingFrames.Length;
                    }
                    overlay.sprite = settings.loadingFrames[frame];
                }
                yield return null;
            }

            // Si apareció "Cargando", dejarla un mínimo para que no parpadee.
            if (loadingShownAt >= 0f)
            {
                float remaining = settings.minLoadingTime - (t - loadingShownAt);
                while (remaining > 0f)
                {
                    remaining -= Time.unscaledDeltaTime;
                    frameTimer += Time.unscaledDeltaTime;
                    if (frameTimer >= settings.loadingFrameDuration)
                    {
                        frameTimer = 0f;
                        frame = (frame + 1) % settings.loadingFrames.Length;
                        overlay.sprite = settings.loadingFrames[frame];
                    }
                    yield return null;
                }
            }

            yield return null; // un cuadro para que la escena nueva inicialice

            if (hasPaw && settings.openFrames != null && settings.openFrames.Length > 0)
                yield return PlayFrames(settings.openFrames, settings.openDurations, 0.04f);
            else
                yield return Fade(1f, 0f, 0.2f);

            overlay.enabled = false;
            overlay.sprite = null;
            busy = false;
        }

        IEnumerator PlayFrames(Sprite[] frames, float[] durations, float fallbackDuration)
        {
            for (int i = 0; i < frames.Length; i++)
            {
                overlay.sprite = frames[i];
                overlay.color = Color.white;
                float d = durations != null && i < durations.Length ? durations[i] : fallbackDuration;
                float elapsed = 0f;
                while (elapsed < d)
                {
                    elapsed += Time.unscaledDeltaTime;
                    yield return null;
                }
            }
        }

        IEnumerator Fade(float from, float to, float duration)
        {
            overlay.sprite = null;
            float elapsed = 0f;
            while (elapsed < duration)
            {
                elapsed += Time.unscaledDeltaTime;
                overlay.color = new Color(0f, 0f, 0f, Mathf.Lerp(from, to, elapsed / duration));
                yield return null;
            }
            overlay.color = new Color(0f, 0f, 0f, to);
        }
    }
}
