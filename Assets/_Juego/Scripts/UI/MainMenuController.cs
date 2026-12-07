using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Pantalla de inicio: CONTINUAR (sigue en el nivel y la sala donde te quedaste), NUEVA PARTIDA (borra el avance,
    /// pide confirmar si había partida, y empieza el Nivel 1), OPCIONES (pantalla completa y
    /// volumen general, de música y de efectos), CRÉDITOS y SALIR.
    /// Si la escena del menú se generó con el menú viejo (JUGAR), se reacomoda sola al arrancar.
    /// </summary>
    public class MainMenuController : MonoBehaviour
    {
        public const int ItemContinue = 0, ItemNew = 1, ItemOptions = 2, ItemCredits = 3, ItemQuit = 4;
        public const string LabelContinue = "CONTINUAR", LabelNew = "NUEVA PARTIDA", LabelConfirm = "¿BORRAR? SÍ";
        public const int OptFullscreen = 0, OptVolume = 1, OptMusic = 2, OptSfx = 3, OptBack = 4;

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
            GameAudio.ApplyVolumeSettings();
            EnsureLayout();
            EnsureVolumeOptions();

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
            if (optionsMenu != null && optionsMenu.items != null && index == optionsMenu.items.Length - 1) index = OptBack;  // VOLVER siempre es el último
            switch (index)
            {
                case OptFullscreen:
                    ToggleFullscreen();
                    break;
                case OptVolume:
                case OptMusic:
                case OptSfx:
                    float v = GetLevel(index) + volumeStep;
                    if (v > 1.001f) v = 0f;
                    SetLevel(index, v);
                    break;
                case OptBack:
                    PlayerPrefs.Save();
                    ShowMain();
                    break;
            }
        }

        void OnOptionsAdjusted(int index, int dir)
        {
            if (index == OptVolume || index == OptMusic || index == OptSfx) SetLevel(index, GetLevel(index) + dir * volumeStep);
            else if (index == OptFullscreen) ToggleFullscreen();
        }

        void ToggleFullscreen()
        {
            bool target = !Screen.fullScreen;
            Screen.fullScreen = target;
            RefreshOptionLabels(target);
        }

        static float GetLevel(int index)
        {
            if (index == OptMusic) return GameProgress.MusicVolume;
            if (index == OptSfx) return GameProgress.SfxVolume;
            return GameProgress.MasterVolume;
        }

        void SetLevel(int index, float value)
        {
            value = Mathf.Round(Mathf.Clamp01(value) * 10f) / 10f;
            if (index == OptMusic) GameProgress.MusicVolume = value;
            else if (index == OptSfx) GameProgress.SfxVolume = value;
            else GameProgress.MasterVolume = value;
            GameAudio.ApplyVolumeSettings();
            GameAudio.Play("ui_tick");   // con el volumen nuevo: al mover EFECTOS se escucha cómo queda
            RefreshOptionLabels();
        }

        /// <summary>
        /// La escena trae 3 botones (PANTALLA, VOLUMEN, VOLVER). Aquí se agregan MÚSICA y EFECTOS copiando el de
        /// VOLUMEN y se reacomodan los 5 un poco más juntos dentro del mismo panel, sin tocar la escena.
        /// </summary>
        void EnsureVolumeOptions()
        {
            if (optionsMenu == null || optionsMenu.items == null || optionsMenu.items.Length != 3) return;
            MenuButtonView full = optionsMenu.items[0], vol = optionsMenu.items[1], back = optionsMenu.items[2];
            if (full == null || vol == null || back == null) return;

            MenuButtonView music = Instantiate(vol, vol.transform.parent);
            music.name = "Boton_Musica";
            MenuButtonView sfx = Instantiate(vol, vol.transform.parent);
            sfx.name = "Boton_Efectos";
            optionsMenu.items = new[] { full, vol, music, sfx, back };

            // Misma columna; de arriba hacia abajo, de 17 en 17 px con botones de 16 px de alto (antes 24 y 20).
            const float ppu = 16f, stepPx = 17f, heightPx = 16f;
            float top = full.transform.position.y + 2f / ppu;   // el primero sube 2 px para centrar el grupo
            for (int i = 0; i < optionsMenu.items.Length; i++)
            {
                MenuButtonView b = optionsMenu.items[i];
                Vector3 p = b.transform.position;
                b.transform.position = new Vector3(p.x, top - i * stepPx / ppu, p.z);
                if (b.background != null && b.background.drawMode != SpriteDrawMode.Simple)
                    b.background.size = new Vector2(b.background.size.x, heightPx / ppu);
            }
            // La ayuda baja para no encimarse con el último botón.
            Transform help = optionsRoot != null ? optionsRoot.transform.Find("Ayuda") : null;
            if (help != null) help.position += new Vector3(0f, -6f / ppu, 0f);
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
            bool split = optionsMenu.items.Length > OptBack;
            optionsMenu.items[OptVolume].SetLabel((split ? "GENERAL: " : "VOLUMEN: ") + Pct(GameProgress.MasterVolume));
            if (split)
            {
                optionsMenu.items[OptMusic].SetLabel("MÚSICA: " + Pct(GameProgress.MusicVolume));
                optionsMenu.items[OptSfx].SetLabel("EFECTOS: " + Pct(GameProgress.SfxVolume));
            }
            optionsMenu.Refresh();
        }

        static string Pct(float v)
        {
            return Mathf.RoundToInt(v * 100f) + "%";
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
