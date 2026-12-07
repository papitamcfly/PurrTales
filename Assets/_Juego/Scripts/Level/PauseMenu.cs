using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;

namespace PurrTales
{
    /// <summary>
    /// Menú de pausa de los niveles (lo agrega LevelHUD solo). Esc o Start lo abre y lo cierra.
    /// Congela el tiempo y el control del gato. Opciones: continuar, reintentar sala, reiniciar nivel,
    /// volver al mapa y menú principal. Se navega con flechas/WASD, cruceta o stick, y con el mouse.
    /// En el editor y en builds de desarrollo hay además "IR A SALA": ← / → eligen la sala y Enter salta a su entrada
    /// (sin contar muerte), para probar desde más adelante sin empezar desde la sala 1.
    /// </summary>
    [DisallowMultipleComponent]
    public class PauseMenu : MonoBehaviour
    {
        public static bool Paused { get; private set; }
        /// <summary>Hay un menú de pausa en la escena (Esc ya no regresa directo al mapa).</summary>
        public static bool Exists { get; private set; }

        static readonly string[] BaseItems = { "CONTINUAR", "REINTENTAR SALA", "REINICIAR NIVEL", "VOLVER AL MAPA", "MENÚ PRINCIPAL" };
        const int WarpItem = 5;
#if UNITY_EDITOR || DEVELOPMENT_BUILD
        const bool RoomSelect = true;
#else
        const bool RoomSelect = false;
#endif
        static readonly Color Gold = new Color(1f, 0.945f, 0.659f, 1f);
        static readonly Color Lavender = new Color(0.863f, 0.839f, 0.91f, 1f);
        static readonly Color Dim = new Color(0.643f, 0.608f, 0.71f, 1f);
        static readonly Color Shade = new Color(0.067f, 0.02f, 0.137f, 1f);
        static readonly Color Arcane = new Color(0.72f, 0.5f, 1f, 1f);

        LevelHUD hud;
        int selected;
        float pausedAt;
        bool stickHeld, stickHeldX;
        int warpIndex = -1;

        int ItemCount { get { return BaseItems.Length + (CanWarp ? 1 : 0); } }

        static bool CanWarp
        {
            get { return RoomSelect && LevelDirector.Instance != null && LevelDirector.Instance.rooms != null && LevelDirector.Instance.rooms.Length > 0; }
        }

        string ItemText(int i)
        {
            if (i < BaseItems.Length) return BaseItems[i];
            RoomZone r = WarpRoom();
            return "IR A SALA: < " + (r != null ? r.roomId : "?") + " >";
        }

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

            if (!Paused)
            {
                if (toggle && !SceneFlow.IsTransitioning) Pause();
                return;
            }

            // El hit-stop u otra corrutina no deben reanudar el mundo detrás del menú.
            Time.timeScale = 0f;

            if (toggle || (gp != null && gp.buttonEast.wasPressedThisFrame))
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
                selected = (selected + dir + ItemCount) % ItemCount;
                GameAudio.Play("ui_move");
            }

            if (selected == WarpItem && CanWarp)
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
                if (dx != 0) { StepWarp(dx); GameAudio.Play("ui_move"); }
            }

            bool confirm = (kb != null && (kb.enterKey.wasPressedThisFrame || kb.numpadEnterKey.wasPressedThisFrame || kb.spaceKey.wasPressedThisFrame)) ||
                           (gp != null && gp.buttonSouth.wasPressedThisFrame);
            if (confirm && Time.unscaledTime - pausedAt > 0.1f)
            {
                if (selected != 0) GameAudio.Play("ui_confirm");
                Choose(selected);
            }
        }

        void Pause()
        {
            Paused = true;
            pausedAt = Time.unscaledTime;
            GameAudio.Play("pause_open");
            selected = 0;
            warpIndex = -1;
            Time.timeScale = 0f;
            PlayerDeathHandler p = hud != null ? hud.player : null;
            if (p != null && p.input != null) p.input.InputLocked = true;
        }

        void Resume()
        {
            if (Paused && isActiveAndEnabled) GameAudio.Play("pause_close");
            Paused = false;
            Time.timeScale = 1f;
            PlayerDeathHandler p = hud != null ? hud.player : null;
            if (p != null && p.input != null && !p.IsDead) p.input.InputLocked = false;
        }

        void Choose(int i)
        {
            switch (i)
            {
                case 0:
                    Resume();
                    break;
                case 1:
                {
                    Resume();
                    PlayerDeathHandler p = hud != null ? hud.player : null;
                    if (p != null && !p.IsDead) p.Die();
                    break;
                }
                case 2:
                    Resume();
                    SceneFlow.LoadScene(SceneManager.GetActiveScene().name);
                    break;
                case 3:
                    Resume();
                    SceneFlow.ReturnToMap();
                    break;
                case 4:
                    Resume();
                    SceneFlow.ReturnToMainMenu();
                    break;
                case WarpItem:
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
            if (!Paused || hud == null) return;
            GUI.depth = -100;
            float s = Mathf.Max(1f, Mathf.Round(Screen.height / 270f));
            Color old = GUI.color;

            GUI.color = new Color(Shade.r, Shade.g, Shade.b, 0.72f);
            GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), Texture2D.whiteTexture);
            int count = ItemCount;
            float w = 170 * s, h = (46 + count * 18) * s;
            Rect panel = new Rect(Screen.width * 0.5f - w * 0.5f, Screen.height * 0.5f - h * 0.5f, w, h);
            GUI.color = new Color(Shade.r, Shade.g, Shade.b, 0.95f);
            GUI.DrawTexture(panel, Texture2D.whiteTexture);
            GUI.color = new Color(Arcane.r, Arcane.g, Arcane.b, 0.8f);
            GUI.DrawTexture(new Rect(panel.x, panel.y, panel.width, s), Texture2D.whiteTexture);
            GUI.DrawTexture(new Rect(panel.x, panel.yMax - s, panel.width, s), Texture2D.whiteTexture);
            GUI.DrawTexture(new Rect(panel.x, panel.y, s, panel.height), Texture2D.whiteTexture);
            GUI.DrawTexture(new Rect(panel.xMax - s, panel.y, s, panel.height), Texture2D.whiteTexture);
            GUI.color = old;

            float cx = Screen.width * 0.5f;
            hud.DrawText("PAUSA", cx, panel.y + 8 * s, s * 2f, Gold, PixelTextAlign.Center);

            Event e = Event.current;
            for (int i = 0; i < count; i++)
            {
                float y = panel.y + (34 + i * 18) * s;
                Rect r = new Rect(panel.x + 8 * s, y - 3 * s, panel.width - 16 * s, 15 * s);
                bool hover = r.Contains(e.mousePosition);
                if (i == WarpItem && hover && e.type == EventType.MouseDown && (e.button == 1 || e.mousePosition.x < r.x + r.width * 0.25f || e.mousePosition.x > r.xMax - r.width * 0.25f))
                {
                    // clic en las orillas (o clic derecho) cambia de sala; en el centro salta
                    selected = i;
                    StepWarp(e.button == 1 || e.mousePosition.x < r.center.x ? -1 : 1);
                    e.Use();
                    continue;
                }
                if (hover && e.type == EventType.MouseMove) selected = i;
                if (hover && e.type == EventType.MouseDown && e.button == 0)
                {
                    selected = i;
                    e.Use();
                    Choose(i);
                    return;
                }
                bool sel = i == selected;
                if (sel)
                {
                    GUI.color = new Color(Arcane.r, Arcane.g, Arcane.b, 0.35f);
                    GUI.DrawTexture(r, Texture2D.whiteTexture);
                    GUI.color = old;
                }
                string label = ItemText(i);
                hud.DrawText(i == WarpItem ? label : (sel ? "> " : "") + label + (sel ? " <" : ""), cx, y, s, sel ? Gold : Lavender, PixelTextAlign.Center);
            }
            hud.DrawText(selected == WarpItem && CanWarp ? "IZQ / DER: ELEGIR SALA - ENTER: IR" : "ESC / START: CONTINUAR", cx, panel.yMax + 6 * s, s, Dim, PixelTextAlign.Center);
        }
    }
}
