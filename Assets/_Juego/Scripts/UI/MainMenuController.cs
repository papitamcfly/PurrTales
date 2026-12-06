using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Pantalla de inicio: JUGAR (mapa), OPCIONES (pantalla completa y volumen), CRÉDITOS y SALIR.
    /// </summary>
    public class MainMenuController : MonoBehaviour
    {
        public const int ItemPlay = 0, ItemOptions = 1, ItemCredits = 2, ItemQuit = 3;
        public const int OptFullscreen = 0, OptVolume = 1, OptBack = 2;

        [Header("Menú principal")]
        public PixelMenu mainMenu;
        public GameObject mainMenuRoot;

        [Header("Opciones")]
        public GameObject optionsRoot;
        public PixelMenu optionsMenu;

        [Header("Créditos")]
        public GameObject creditsRoot;
        public PixelMenu creditsMenu;

        [Header("Escenas")]
        public string mapScene = LevelCatalog.MapScene;

        [Tooltip("Paso de volumen al ajustar con izquierda/derecha.")]
        public float volumeStep = 0.1f;

        void Start()
        {
            AudioListener.volume = GameProgress.MasterVolume;

            if (mainMenu != null)
            {
                mainMenu.Submitted += OnMainSubmitted;
            }
            if (optionsMenu != null)
            {
                optionsMenu.Submitted += OnOptionsSubmitted;
                optionsMenu.Adjusted += OnOptionsAdjusted;
                optionsMenu.BackRequested += ShowMain;
            }
            if (creditsMenu != null)
            {
                creditsMenu.Submitted += delegate { ShowMain(); };
                creditsMenu.BackRequested += ShowMain;
            }

            ShowMain();
            if (mainMenu != null) mainMenu.Select(ItemPlay, true);
        }

        void ShowMain()
        {
            SetActive(optionsRoot, false);
            SetActive(creditsRoot, false);
            SetActive(mainMenuRoot, true);
        }

        void ShowOptions()
        {
            SetActive(mainMenuRoot, false);
            SetActive(creditsRoot, false);
            SetActive(optionsRoot, true);
            RefreshOptionLabels();
            if (optionsMenu != null) optionsMenu.Select(OptFullscreen, true);
        }

        void ShowCredits()
        {
            SetActive(mainMenuRoot, false);
            SetActive(optionsRoot, false);
            SetActive(creditsRoot, true);
            if (creditsMenu != null) creditsMenu.Select(0, true);
        }

        static void SetActive(GameObject go, bool value)
        {
            if (go != null && go.activeSelf != value) go.SetActive(value);
        }

        void OnMainSubmitted(int index)
        {
            switch (index)
            {
                case ItemPlay:
                    SceneFlow.LoadScene(mapScene);
                    break;
                case ItemOptions:
                    ShowOptions();
                    break;
                case ItemCredits:
                    ShowCredits();
                    break;
                case ItemQuit:
                    Quit();
                    break;
            }
        }

        void OnOptionsSubmitted(int index)
        {
            switch (index)
            {
                case OptFullscreen:
                    ToggleFullscreen();
                    break;
                case OptVolume:
                    float v = GameProgress.MasterVolume + volumeStep;
                    if (v > 1.001f) v = 0f;
                    SetVolume(v);
                    break;
                case OptBack:
                    PlayerPrefs.Save();
                    ShowMain();
                    break;
            }
        }

        void OnOptionsAdjusted(int index, int dir)
        {
            if (index == OptVolume) SetVolume(GameProgress.MasterVolume + dir * volumeStep);
            else if (index == OptFullscreen) ToggleFullscreen();
        }

        void ToggleFullscreen()
        {
            bool target = !Screen.fullScreen;
            Screen.fullScreen = target;
            RefreshOptionLabels(target);
        }

        void SetVolume(float value)
        {
            value = Mathf.Round(Mathf.Clamp01(value) * 10f) / 10f;
            GameProgress.MasterVolume = value;
            AudioListener.volume = value;
            RefreshOptionLabels();
        }

        void RefreshOptionLabels()
        {
            RefreshOptionLabels(Screen.fullScreen);
        }

        // Screen.fullScreen se aplica al final del cuadro, por eso se pasa el valor esperado.
        void RefreshOptionLabels(bool fullscreen)
        {
            if (optionsMenu == null || optionsMenu.items == null || optionsMenu.items.Length < 2) return;
            optionsMenu.items[OptFullscreen].SetLabel(fullscreen ? "PANTALLA: COMPLETA" : "PANTALLA: VENTANA");
            int pct = Mathf.RoundToInt(GameProgress.MasterVolume * 100f);
            optionsMenu.items[OptVolume].SetLabel("VOLUMEN: " + pct + "%");
            optionsMenu.Refresh();
        }

        static void Quit()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }
    }
}
