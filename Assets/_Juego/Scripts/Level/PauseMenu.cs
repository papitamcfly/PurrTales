using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;

namespace PurrTales
{
    /// <summary>
    /// Menú de pausa de los niveles (lo agrega LevelHUD solo). Esc o Start lo abre y lo cierra.
    /// Congela el tiempo y el control del gato. Opciones: continuar, reintentar sala, reiniciar nivel,
    /// MÚSICA y EFECTOS (izquierda/derecha ajustan el volumen al momento), CONTROLES (pantalla con teclado y control),
    /// volver al mapa y menú principal. Se navega con flechas/WASD, cruceta o stick, y con el mouse.
    /// En el editor, en builds de desarrollo y con el MODO DEMO activo hay además "IR A SALA": izquierda/derecha eligen
    /// la sala y Enter salta a su entrada (sin contar muerte), para probar desde más adelante.
    /// </summary>
    [DisallowMultipleComponent]
    public class PauseMenu : MonoBehaviour
    {
        public static bool Paused { get; private set; }
        /// <summary>Hay un menú de pausa en la escena (Esc ya no regresa directo al mapa).</summary>
        public static bool Exists { get; private set; }

        enum Item { Continue, Retry, Restart, Music, Sfx, Controls, Map, MainMenu, Warp }

#if UNITY_EDITOR || DEVELOPMENT_BUILD
        const bool DevBuild = true;
#else
        const bool DevBuild = false;
#endif
        const float VolumeStep = 0.1f;

        LevelHUD hud;
        int selected;
        float pausedAt;
        bool stickHeld, stickHeldX;
        int warpIndex = -1;
        bool showControls;
        float controlsAt;
        readonly List<Item> items = new List<Item>();

        static bool CanWarp
        {
            get
            {
                return (DevBuild || GameProgress.DemoMode) && LevelDirector.Instance != null
                       && LevelDirector.Instance.rooms != null && LevelDirector.Instance.rooms.Length > 0;
            }
        }

        void BuildItems()
        {
            items.Clear();
            items.Add(Item.Continue);
            items.Add(Item.Retry);
            items.Add(Item.Restart);
            items.Add(Item.Music);
            items.Add(Item.Sfx);
            items.Add(Item.Controls);
            items.Add(Item.Map);
            items.Add(Item.MainMenu);
            if (CanWarp) items.Add(Item.Warp);
        }

        static bool Adjustable(Item it) { return it == Item.Music || it == Item.Sfx || it == Item.Warp; }

        string ItemText(Item it)
        {
            switch (it)
            {
                case Item.Continue: return "CONTINUAR";
                case Item.Retry: return "REINTENTAR SALA";
                case Item.Restart: return "REINICIAR NIVEL";
                case Item.Music: return "MÚSICA:  - " + Pct(GameProgress.MusicVolume) + " +";
                case Item.Sfx: return "EFECTOS:  - " + Pct(GameProgress.SfxVolume) + " +";
                case Item.Controls: return "CONTROLES";
                case Item.Map: return "VOLVER AL MAPA";
                case Item.MainMenu: return "MENÚ PRINCIPAL";
                default:
                {
                    RoomZone r = WarpRoom();
                    return "IR A SALA:  - " + (r != null ? r.roomId : "?") + " +";
                }
            }
        }

        static string Pct(float v) { return Mathf.RoundToInt(v * 100f) + "%"; }

        RoomZone WarpRoom()
        {
            RoomZone[] rooms = LevelDirector.Instance != null ? LevelDirector.Instance.rooms : null;
            if (rooms == null || rooms.Length == 0) return null;
            if (warpIndex < 0 || warpIndex >= rooms.Length)
            {
                warpIndex = 0;
                RoomZone cur = LevelDirector.Instance.CurrentRoom;
                for (int k = 0; k < rooms.Length; k++) if (rooms[k] == cur) warpIndex = k;
            }
            return rooms[warpIndex];
        }

        void StepWarp(int d)
        {
            RoomZone[] rooms = LevelDirector.Instance.rooms;
            WarpRoom();
            for (int n = 0; n < rooms.Length; n++)
            {
                warpIndex = (warpIndex + d + rooms.Length) % rooms.Length;
                if (rooms[warpIndex] != null && rooms[warpIndex].entryCheckpoint != null) break;
            }
        }

        void Adjust(Item it, int d)
        {
            if (it == Item.Warp) { StepWarp(d); GameAudio.Play("ui_move"); return; }
            if (it == Item.Music) GameProgress.MusicVolume = Mathf.Round((GameProgress.MusicVolume + d * VolumeStep) * 10f) / 10f;
            else if (it == Item.Sfx) GameProgress.SfxVolume = Mathf.Round((GameProgress.SfxVolume + d * VolumeStep) * 10f) / 10f;
            PlayerPrefs.Save();
            GameAudio.ApplyVolumeSettings();
            GameAudio.Play("ui_move");
        }

        void Awake()
        {
            hud = GetComponent<LevelHUD>();
        }

        void OnEnable()
        {
            Exists = true;
        }

        void OnDisable()
        {
            Exists = false;
            if (Paused) Resume();
        }

        void Update()
        {
            Keyboard kb = Keyboard.current;
            Gamepad gp = Gamepad.current;
            bool toggle = (kb != null && kb.escapeKey.wasPressedThisFrame) || (gp != null && gp.startButton.wasPressedThisFrame);
            bool back = gp != null && gp.buttonEast.wasPressedThisFrame;
            bool confirm = (kb != null && (kb.enterKey.wasPressedThisFrame || kb.numpadEnterKey.wasPressedThisFrame || kb.spaceKey.wasPressedThisFrame)) ||
                           (gp != null && gp.buttonSouth.wasPressedThisFrame);

            if (!Paused)
            {
                if (toggle && !SceneFlow.IsTransitioning) Pause();
                return;
            }

            // El hit-stop u otra corrutina no deben reanudar el mundo detrás del menú.
            Time.timeScale = 0f;

            if (showControls)
            {
                // Cualquier botón de aceptar o de regresar cierra la pantalla de controles y vuelve a la pausa.
                if ((toggle || back || confirm) && Time.unscaledTime - controlsAt > 0.15f)
                {
                    showControls = false;
                    GameAudio.Play("ui_move");
                }
                return;
            }

            if (toggle || back)
            {
                Resume();
                return;
            }

            int dir = 0;
            if (kb != null)
            {
                if (kb.upArrowKey.wasPressedThisFrame || kb.wKey.wasPressedThisFrame) dir = -1;
                if (kb.downArrowKey.wasPressedThisFrame || kb.sKey.wasPressedThisFrame) dir = 1;
            }
            if (gp != null)
            {
                if (gp.dpad.up.wasPressedThisFrame) dir = -1;
                if (gp.dpad.down.wasPressedThisFrame) dir = 1;
                float y = gp.leftStick.ReadValue().y;
                if (Mathf.Abs(y) > 0.6f)
                {
                    if (!stickHeld) dir = y > 0f ? -1 : 1;
                    stickHeld = true;
                }
                else if (Mathf.Abs(y) < 0.3f) stickHeld = false;
            }
            if (dir != 0)
            {
                selected = (selected + dir + items.Count) % items.Count;
                GameAudio.Play("ui_move");
            }

            Item cur = items[Mathf.Clamp(selected, 0, items.Count - 1)];
            if (Adjustable(cur))
            {
                int dx = 0;
                if (kb != null)
                {
                    if (kb.leftArrowKey.wasPressedThisFrame || kb.aKey.wasPressedThisFrame) dx = -1;
                    if (kb.rightArrowKey.wasPressedThisFrame || kb.dKey.wasPressedThisFrame) dx = 1;
                }
                if (gp != null)
                {
                    if (gp.dpad.left.wasPressedThisFrame) dx = -1;
                    if (gp.dpad.right.wasPressedThisFrame) dx = 1;
                    float x = gp.leftStick.ReadValue().x;
                    if (Mathf.Abs(x) > 0.6f)
                    {
                        if (!stickHeldX) dx = x > 0f ? 1 : -1;
                        stickHeldX = true;
                    }
                    else if (Mathf.Abs(x) < 0.3f) stickHeldX = false;
                }
                if (dx != 0) Adjust(cur, dx);
            }

            if (confirm && Time.unscaledTime - pausedAt > 0.1f)
            {
                if (cur != Item.Continue) GameAudio.Play("ui_confirm");
                Choose(cur);
            }
        }

        void Pause()
        {
            BuildItems();
            Paused = true;
            pausedAt = Time.unscaledTime;
            GameAudio.Play("pause_open");
            selected = 0;
            warpIndex = -1;
            showControls = false;
            Time.timeScale = 0f;
            PlayerDeathHandler p = hud != null ? hud.player : null;
            if (p != null && p.input != null) p.input.InputLocked = true;
        }

        void Resume()
        {
            if (Paused && isActiveAndEnabled) GameAudio.Play("pause_close");
            Paused = false;
            showControls = false;
            Time.timeScale = 1f;
            PlayerDeathHandler p = hud != null ? hud.player : null;
            if (p != null && p.input != null && !p.IsDead) p.input.InputLocked = false;
        }

        void Choose(Item it)
        {
            switch (it)
            {
                case Item.Continue:
                    Resume();
                    break;
                case Item.Retry:
                {
                    Resume();
                    PlayerDeathHandler p = hud != null ? hud.player : null;
                    if (p != null && !p.IsDead) p.Die();
                    break;
                }
                case Item.Restart:
                    Resume();
                    SceneFlow.LoadScene(SceneManager.GetActiveScene().name);
                    break;
                case Item.Music:
                case Item.Sfx:
                {
                    // Enter sube un paso; de 100% da la vuelta a 0%
                    float v = it == Item.Music ? GameProgress.MusicVolume : GameProgress.SfxVolume;
                    if (v >= 0.999f) Adjust(it, -10);
                    else Adjust(it, 1);
                    break;
                }
                case Item.Controls:
                    showControls = true;
                    controlsAt = Time.unscaledTime;
                    break;
                case Item.Map:
                    Resume();
                    SceneFlow.ReturnToMap();
                    break;
                case Item.MainMenu:
                    Resume();
                    SceneFlow.ReturnToMainMenu();
                    break;
                case Item.Warp:
                {
                    RoomZone r = WarpRoom();
                    Resume();
                    if (LevelDirector.Instance != null) LevelDirector.Instance.WarpTo(r);
                    break;
                }
            }
        }

        void OnGUI()
        {
            if (!Paused || hud == null || hud.font == null) return;
            GUI.depth = -100;
            float s = PixelGUI.Scale(270f);

            if (showControls)
            {
                PixelGUI.DrawControls(hud.font, s, 1f, "ESC / ENTER / B: VOLVER");
                return;
            }

            PixelGUI.Fill(new Rect(0, 0, Screen.width, Screen.height), new Color(PixelGUI.Shade.r, PixelGUI.Shade.g, PixelGUI.Shade.b, 0.72f));
            int count = items.Count;
            float w = 170 * s, h = (46 + count * 18) * s;
            Rect panel = new Rect(Screen.width * 0.5f - w * 0.5f, Screen.height * 0.5f - h * 0.5f, w, h);
            PixelGUI.Panel(panel, s, new Color(PixelGUI.Arcane.r, PixelGUI.Arcane.g, PixelGUI.Arcane.b, 0.8f));

            float cx = Screen.width * 0.5f;
            hud.DrawText("PAUSA", cx, panel.y + 8 * s, s * 2f, PixelGUI.Gold, PixelTextAlign.Center);

            Event e = Event.current;
            for (int i = 0; i < count; i++)
            {
                Item it = items[i];
                float y = panel.y + (34 + i * 18) * s;
                Rect r = new Rect(panel.x + 8 * s, y - 3 * s, panel.width - 16 * s, 15 * s);
                bool hover = r.Contains(e.mousePosition);
                if (Adjustable(it) && hover && e.type == EventType.MouseDown &&
                    (e.button == 1 || e.mousePosition.x < r.x + r.width * 0.25f || e.mousePosition.x > r.xMax - r.width * 0.25f))
                {
                    // clic en las orillas (o clic derecho) baja/sube; en el centro de IR A SALA salta
                    selected = i;
                    Adjust(it, e.button == 1 || e.mousePosition.x < r.center.x ? -1 : 1);
                    e.Use();
                    continue;
                }
                if (hover && e.type == EventType.MouseMove) selected = i;
                if (hover && e.type == EventType.MouseDown && e.button == 0)
                {
                    selected = i;
                    e.Use();
                    Choose(it);
                    return;
                }
                bool sel = i == selected;
                if (sel) PixelGUI.Fill(r, new Color(PixelGUI.Arcane.r, PixelGUI.Arcane.g, PixelGUI.Arcane.b, 0.35f));
                hud.DrawText(ItemText(it), cx, y, s, sel ? PixelGUI.Gold : PixelGUI.Lavender, PixelTextAlign.Center);
            }

            Item cur = items[Mathf.Clamp(selected, 0, count - 1)];
            string help = cur == Item.Warp ? "IZQ / DER: ELEGIR SALA - ENTER: IR"
                        : (cur == Item.Music || cur == Item.Sfx ? "IZQ / DER: AJUSTAR VOLUMEN" : "ESC / START: CONTINUAR");
            hud.DrawText(help, cx, panel.yMax + 6 * s, s, PixelGUI.Dim, PixelTextAlign.Center);
        }
    }
}
