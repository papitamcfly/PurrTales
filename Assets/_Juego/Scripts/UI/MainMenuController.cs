using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Pantalla de inicio: CONTINUAR (sigue en el nivel y la sala donde te quedaste), NUEVA PARTIDA (borra el avance,
    /// pide confirmar si había partida, y empieza el Nivel 1), OPCIONES (pantalla completa y volumen), CRÉDITOS y SALIR.
    /// Si la escena del menú se generó con el menú viejo (JUGAR), se reacomoda sola al arrancar.
    /// </summary>
    public class MainMenuController : MonoBehaviour
    {
        public const int ItemContinue = 0, ItemNew = 1, ItemOptions = 2, ItemCredits = 3, ItemQuit = 4;
        public const string LabelContinue = "CONTINUAR", LabelNew = "NUEVA PARTIDA", LabelConfirm = "¿BORRAR? SÍ";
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

        bool confirmNew;

        void Start()
        {
            AudioListener.volume = GameProgress.MasterVolume;
            EnsureLayout();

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
            if (mainMenu != null) mainMenu.Select(GameProgress.HasSave ? ItemContinue : ItemNew, true);
        }

        /// <summary>Convierte el menú viejo de 4 botones (JUGAR...) en el de 5 (CONTINUAR, NUEVA PARTIDA...).</summary>
        void EnsureLayout()
        {
            if (mainMenu == null || mainMenu.items == null) return;
            MenuButtonView[] old = mainMenu.items;
            if (old.Length == 4 && old[0] != null && old[1] != null)
            {
                MenuButtonView clone = Instantiate(old[0], old[0].transform.parent);
                clone.name = "Boton_NUEVA PARTIDA";
                Vector3 p0 = old[0].transform.position;
                Vector3 step = old[1].transform.position - p0;          // 24 px entre botones
                Vector3 newStep = step * (22f / 24f);
                Vector3 start = p0 - step * (8f / 24f);
                var items = new[] { old[0], clone, old[1], old[2], old[3] };
                for (int i = 0; i < items.Length; i++)
                {
                    Vector3 p = start + newStep * i;
                    items[i].transform.position = new Vector3(p.x, p.y, items[i].transform.position.z);
                }
                mainMenu.items = items;
            }
            if (mainMenu.items.Length >= 5)
            {
                mainMenu.items[ItemContinue].name = "Boton_CONTINUAR";
                mainMenu.items[ItemContinue].SetLabel(LabelContinue);
                mainMenu.items[ItemContinue].interactable = GameProgress.HasSave;
                mainMenu.items[ItemNew].SetLabel(LabelNew);
            }
        }

        void Update()
        {
            // La confirmación de NUEVA PARTIDA se cancela al moverse a otro botón.
            if (confirmNew && mainMenu != null && mainMenu.Selected != ItemNew)
            {
                confirmNew = false;
                if (mainMenu.items != null && mainMenu.items.Length > ItemNew) mainMenu.items[ItemNew].SetLabel(LabelNew);
            }
        }

        void ShowMain()
        {
            SetActive(optionsRoot, false);
            SetActive(creditsRoot, false);
            SetActive(mainMenuRoot, true);
            GameAudio.PlayMusic("menu");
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
            GameAudio.PlayMusic("creditos");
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
                case ItemContinue:
                    Continue();
                    break;
                case ItemNew:
                    NewGame();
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

        void Continue()
        {
            if (!GameProgress.HasSave) return;
            int level = GameProgress.SavedLevel;
            LevelCatalog.LevelInfo info;
            if (level > 0 && LevelCatalog.TryGet(level, out info))
            {
                GameProgress.SetPendingRoom(level, GameProgress.SavedRoom);
                GameProgress.LastMapNode = level;
                if (SceneFlow.EnterLevel(level)) return;
            }
            SceneFlow.LoadScene(mapScene);
        }

        void NewGame()
        {
            if (GameProgress.HasSave && !confirmNew)
            {
                // primera vez: pide confirmar para no borrar la partida por accidente
                confirmNew = true;
                if (mainMenu != null) mainMenu.items[ItemNew].SetLabel(LabelConfirm);
                return;
            }
            confirmNew = false;
            GameProgress.NewGame();
            GameProgress.LastMapNode = 1;
            if (!SceneFlow.EnterLevel(1)) SceneFlow.LoadScene(mapScene);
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
            GameAudio.Play("ui_tick");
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
