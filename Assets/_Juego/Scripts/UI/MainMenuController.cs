using UnityEngine;
using UnityEngine.InputSystem;

namespace PurrTales
{
    /// <summary>
    /// Pantalla de inicio: CONTINUAR (sigue en el nivel y la sala donde te quedaste), NUEVA PARTIDA (borra el avance,
    /// pide confirmar si había partida, y empieza el Nivel 1), MAPA DE NIVELES, OPCIONES (pantalla completa y
    /// volumen general, de música y de efectos), CONTROLES (teclado y control), CRÉDITOS y SALIR.
    /// F9 (o mantener Select y presionar Start en el control) prende/apaga el MODO DEMO para presentar: desbloquea los
    /// 3 niveles en el mapa y deja "IR A SALA" en la pausa también en el .exe final.
    /// Si la escena del menú se generó con un menú viejo (4 o 5 botones), se reacomoda sola al arrancar.
    /// </summary>
    public class MainMenuController : MonoBehaviour
    {
        public const int ItemContinue = 0, ItemNew = 1, ItemMap = 2, ItemOptions = 3, ItemControls = 4, ItemCredits = 5, ItemQuit = 6;
        public const string LabelContinue = "CONTINUAR", LabelNew = "NUEVA PARTIDA", LabelConfirm = "¿BORRAR? SÍ",
            LabelMap = "MAPA DE NIVELES", LabelControls = "CONTROLES";
        /// <summary>Etiquetas del menú principal en orden (las usa también el constructor de la escena).</summary>
        public static readonly string[] MainLabels = { LabelContinue, LabelNew, LabelMap, "OPCIONES", LabelControls, "CRÉDITOS", "SALIR" };
        /// <summary>Distribución en pixeles de la pantalla de 384x216: botones de 18 px cada 20 px desde y=58.</summary>
        public const float ButtonTopPx = 58f, ButtonStepPx = 20f, ButtonHeightPx = 18f;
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
        bool showControls;
        float controlsAt;
        int reenableMenuFrame = -1;
        float demoToastUntil;
        BitmapFont font;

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

        /// <summary>
        /// Convierte un menú viejo (4 botones: JUGAR...; o 5: CONTINUAR, NUEVA PARTIDA...) en el de 7 botones, con la
        /// misma distribución que genera PurrTalesMenuBuilder. Con la escena ya regenerada no cambia nada.
        /// </summary>
        void EnsureLayout()
        {
            if (mainMenu == null || mainMenu.items == null) return;
            MenuButtonView[] old = mainMenu.items;
            if ((old.Length == 4 || old.Length == 5) && old[0] != null)
            {
                const float ppu = 16f;
                float firstCenterPx = old.Length == 4 ? 84f : 76f;   // centro del primer botón en el layout viejo
                Transform parent = old[0].transform.parent;
                System.Func<string, MenuButtonView> clone = delegate (string label)
                {
                    MenuButtonView c = Instantiate(old[0], parent);
                    c.name = "Boton_" + label;
                    return c;
                };
                MenuButtonView[] items = old.Length == 4
                    ? new[] { old[0], clone(LabelNew), clone(LabelMap), old[1], clone(LabelControls), old[2], old[3] }
                    : new[] { old[0], old[1], clone(LabelMap), old[2], clone(LabelControls), old[3], old[4] };
                float y0 = old[0].transform.position.y;
                for (int i = 0; i < items.Length; i++)
                {
                    float centerPx = ButtonTopPx + ButtonHeightPx * 0.5f + ButtonStepPx * i;
                    Vector3 p = items[i].transform.position;
                    items[i].transform.position = new Vector3(p.x, y0 + (firstCenterPx - centerPx) / ppu, p.z);
                    if (items[i].background != null && items[i].background.drawMode != SpriteDrawMode.Simple)
                        items[i].background.size = new Vector2(items[i].background.size.x, ButtonHeightPx / ppu);
                }
                mainMenu.items = items;
            }
            for (int i = 0; i < mainMenu.items.Length && i < MainLabels.Length; i++)
            {
                if (mainMenu.items[i] == null) continue;
                mainMenu.items[i].name = "Boton_" + MainLabels[i];
                mainMenu.items[i].SetLabel(MainLabels[i]);
            }
            if (mainMenu.items.Length > ItemContinue && mainMenu.items[ItemContinue] != null)
                mainMenu.items[ItemContinue].interactable = GameProgress.HasSave;
            if (mainMenu.items.Length > 0 && mainMenu.items[0] != null && mainMenu.items[0].label != null)
                font = mainMenu.items[0].label.font;
        }

        void Update()
        {
            Keyboard kb = Keyboard.current;
            Gamepad gp = Gamepad.current;

            // el menú se vuelve a prender un cuadro después de cerrar CONTROLES, para que la misma tecla no lo reabra
            if (reenableMenuFrame >= 0 && Time.frameCount > reenableMenuFrame && mainMenu != null)
            {
                reenableMenuFrame = -1;
                mainMenu.enabled = true;
                mainMenu.Select(ItemControls, true);
            }

            if (showControls)
            {
                bool close = (kb != null && (kb.escapeKey.wasPressedThisFrame || kb.enterKey.wasPressedThisFrame || kb.numpadEnterKey.wasPressedThisFrame || kb.spaceKey.wasPressedThisFrame))
                             || (gp != null && (gp.buttonEast.wasPressedThisFrame || gp.buttonSouth.wasPressedThisFrame || gp.startButton.wasPressedThisFrame))
                             || (Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame);
                if (close && Time.unscaledTime - controlsAt > 0.15f) HideControls();
                return;
            }

            // MODO DEMO: F9, o Select + Start en el control
            bool demo = (kb != null && kb.f9Key.wasPressedThisFrame) ||
                        (gp != null && gp.selectButton.isPressed && gp.startButton.wasPressedThisFrame);
            if (demo)
            {
                GameProgress.DemoMode = !GameProgress.DemoMode;
                demoToastUntil = Time.unscaledTime + 2.5f;
                GameAudio.Play("ui_confirm");
            }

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
                case ItemMap:
                    SceneFlow.LoadScene(mapScene);
                    break;
                case ItemOptions:
                    ShowOptions();
                    break;
                case ItemControls:
                    ShowControls();
                    break;
                case ItemCredits:
                    ShowCredits();
                    break;
                case ItemQuit:
                    Quit();
                    break;
            }
        }

        void ShowControls()
        {
            showControls = true;
            controlsAt = Time.unscaledTime;
            if (mainMenu != null) mainMenu.enabled = false;
        }

        void HideControls()
        {
            showControls = false;
            GameAudio.Play("ui_move");
            reenableMenuFrame = Time.frameCount;
        }

        void OnGUI()
        {
            if (font == null) return;
            float s = PixelGUI.Scale(270f);
            if (showControls)
            {
                GUI.depth = -100;
                PixelGUI.DrawControls(font, s, 1f, "ESC / ENTER / B: VOLVER");
                return;
            }
            if (Time.unscaledTime < demoToastUntil)
            {
                string msg = GameProgress.DemoMode ? "MODO DEMO: ACTIVADO (3 NIVELES + IR A SALA)" : "MODO DEMO: DESACTIVADO";
                float w = PixelGUI.Measure(font, msg, s) + 16f * s;
                Rect r = new Rect(Screen.width * 0.5f - w * 0.5f, 6f * s, w, 16f * s);
                PixelGUI.Panel(r, s, PixelGUI.Arcane);
                PixelGUI.DrawText(font, msg, Screen.width * 0.5f, r.y + 3f * s, s, PixelGUI.Gold, PixelTextAlign.Center);
            }
            else if (GameProgress.DemoMode)
            {
                PixelGUI.DrawText(font, "MODO DEMO", Screen.width - 6f * s, 6f * s, s, PixelGUI.Arcane, PixelTextAlign.Right);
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
