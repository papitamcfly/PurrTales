using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// HUD del nivel dibujado con la fuente pixel del juego (UI_Fuente_5x7) sobre IMGUI:
    /// gemas x/10, muertes, título de cada sala al entrar, avisos y la pantalla de nivel completado.
    /// </summary>
    public class LevelHUD : MonoBehaviour
    {
        public BitmapFont font;
        public Sprite gemIcon;
        public PlayerDeathHandler player;
        public LevelGoal goal;
        [Tooltip("Alto de referencia en pixeles de juego: la escala del HUD es Screen.height / este valor (redondeado).")]
        public float referenceHeight = 270f;

        static readonly Color Gold = new Color(1f, 0.945f, 0.659f, 1f);
        static readonly Color Lavender = new Color(0.863f, 0.839f, 0.91f, 1f);
        static readonly Color Dim = new Color(0.643f, 0.608f, 0.71f, 1f);
        static readonly Color Pink = new Color(0.937f, 0.435f, 0.69f, 1f);
        static readonly Color Shadow = new Color(0.067f, 0.02f, 0.137f, 0.85f);

        string titleMain, titleSub;
        float titleAt = -99f;
        string toastMain, toastSub;
        float toastAt = -99f, toastDuration;
        float gemPulseAt = -99f;
        struct PendingToast { public string main, sub; public float seconds; }
        readonly List<PendingToast> toastQueue = new List<PendingToast>();
        bool completed;
        float completedAt;
        int completedGems, completedDeaths;
        float completedTime;

        void OnEnable()
        {
            if (goal != null) goal.GoalReached += OnGoal;
        }

        void OnDisable()
        {
            if (goal != null) goal.GoalReached -= OnGoal;
        }

        public void ShowRoomTitle(RoomZone room)
        {
            titleMain = room.roomId + " - " + room.roomName.ToUpperInvariant();
            titleSub = "ZONA " + room.zoneLetter + " - " + room.zoneName.ToUpperInvariant();
            titleAt = Time.unscaledTime;
        }

        /// <summary>
        /// Muestra un aviso. Si ya hay uno en pantalla, el nuevo espera su turno; con
        /// <paramref name="interrupt"/> se muestra ya y el que estaba se repite después; con
        /// <paramref name="next"/> se adelanta en la cola.
        /// </summary>
        public void Toast(string main, string sub, float seconds, bool interrupt = false, bool next = false)
        {
            bool busy = !string.IsNullOrEmpty(toastMain) && Time.unscaledTime - toastAt < toastDuration + 0.2f;
            if (busy && !interrupt)
            {
                var p = new PendingToast { main = main, sub = sub, seconds = seconds };
                if (next) toastQueue.Insert(0, p); else toastQueue.Add(p);
                return;
            }
            if (busy && interrupt)
                toastQueue.Insert(0, new PendingToast { main = toastMain, sub = toastSub, seconds = toastDuration });
            ShowToastNow(main, sub, seconds);
        }

        void ShowToastNow(string main, string sub, float seconds)
        {
            toastMain = main;
            toastSub = sub;
            toastAt = Time.unscaledTime;
            toastDuration = seconds;
            GameAudio.Play("toast", 0.7f);
        }

        void Update()
        {
            // Siguiente aviso en cola cuando el actual terminó de desvanecerse.
            if (toastQueue.Count > 0 && Time.unscaledTime - toastAt > toastDuration + 0.75f)
            {
                PendingToast t = toastQueue[0];
                toastQueue.RemoveAt(0);
                ShowToastNow(t.main, t.sub, t.seconds);
            }
        }

        public void PulseGems()
        {
            gemPulseAt = Time.unscaledTime;
        }

        void OnGoal(LevelGoal g)
        {
            completed = true;
            completedAt = Time.unscaledTime;
            completedGems = LevelSession.Gems;
            completedDeaths = player != null ? player.DeathCount : g.DeathsAtGoal;
            completedTime = g.ReachedAtTime;
        }

        void Awake()
        {
            // Menú de pausa en todos los niveles (no hace falta reconstruir las escenas).
            if (GetComponent<PauseMenu>() == null) gameObject.AddComponent<PauseMenu>();
        }

        float Scale()
        {
            return Mathf.Max(1f, Mathf.Round(Screen.height / Mathf.Max(100f, referenceHeight)));
        }

        void OnGUI()
        {
            if (font == null)
            {
                // Sin la fuente pixel (no se generó el menú): HUD mínimo con la fuente de IMGUI.
                GUI.Label(new Rect(10, 10, 400, 24), "GEMAS " + LevelSession.Gems + "/" + LevelSession.TotalGems +
                    "   MUERTES " + (player != null ? player.DeathCount : 0));
                return;
            }
            float s = Scale();
            float now = Time.unscaledTime;

            DrawTacticalOverlay(s);

            // ---- Gemas y muertes (arriba a la izquierda)
            float x = 8 * s, y = 8 * s;
            float pulse = Mathf.Clamp01(1f - (now - gemPulseAt) / 0.5f);
            if (gemIcon != null)
            {
                float k = 1f + pulse * 0.35f;
                float size = 16 * s * k;
                DrawSprite(gemIcon, new Rect(x + 8 * s - size * 0.5f, y + 8 * s - size * 0.5f, size, size), Color.white);
            }
            string gems = LevelSession.Gems + "/" + Mathf.Max(LevelSession.TotalGems, 0);
            DrawText(gems, x + 20 * s, y + 3 * s, s, Color.Lerp(Lavender, Pink, pulse), PixelTextAlign.Left);
            int deaths = player != null ? player.DeathCount : 0;
            DrawText("MUERTES " + deaths, x, y + 20 * s, s, Dim, PixelTextAlign.Left);

            // ---- Ayuda fija
            DrawText("R REINTENTAR - TAB VISTA - ESC PAUSA", x, Screen.height - 16 * s, s, new Color(Dim.r, Dim.g, Dim.b, 0.6f), PixelTextAlign.Left);

            // ---- Título de sala
            float ta = Fade(now - titleAt, 0.25f, 1.8f, 0.45f);
            if (ta > 0f && !string.IsNullOrEmpty(titleMain))
            {
                float cy = 26 * s;
                DrawText(titleMain, Screen.width * 0.5f, cy, s * 2f, WithA(Gold, ta), PixelTextAlign.Center);
                DrawText(titleSub, Screen.width * 0.5f, cy + 24 * s, s, WithA(Lavender, ta), PixelTextAlign.Center);
            }

            // ---- Aviso
            float oa = Fade(now - toastAt, 0.2f, toastDuration, 0.5f);
            if (oa > 0f && !string.IsNullOrEmpty(toastMain))
            {
                float cy = Screen.height * 0.62f;
                DrawText(toastMain, Screen.width * 0.5f, cy, s * 2f, WithA(Gold, oa), PixelTextAlign.Center);
                if (!string.IsNullOrEmpty(toastSub))
                    DrawText(toastSub, Screen.width * 0.5f, cy + 24 * s, s, WithA(Lavender, oa), PixelTextAlign.Center);
            }

            // ---- Nivel completado
            if (completed)
            {
                bool finalVictory = (goal != null && goal.levelNumber == 3) ||
                                    (LevelDirector.Instance != null && LevelDirector.Instance.levelNumber == 3);
                float a = Mathf.Clamp01((now - completedAt) / 0.4f);
                float pw = (finalVictory ? 286f : 240f) * s;
                float ph = (finalVictory ? 112f : 92f) * s;
                Rect panel = new Rect(Screen.width * 0.5f - pw * 0.5f, Screen.height * 0.5f - ph * 0.5f, pw, ph);
                Color old = GUI.color;
                GUI.color = WithA(Shadow, 0.88f * a);
                GUI.DrawTexture(panel, Texture2D.whiteTexture);
                GUI.color = old;
                float cy = panel.y + 10 * s;
                if (finalVictory)
                {
                    DrawText("¡HECHICERA RESCATADA!", Screen.width * 0.5f, cy, s * 2f, WithA(Gold, a), PixelTextAlign.Center);
                    DrawText("¡HAS COMPLETADO PURR-TALES!", Screen.width * 0.5f, cy + 26 * s, s, WithA(Pink, a), PixelTextAlign.Center);
                    DrawText("GEMAS " + completedGems + "/" + LevelSession.TotalGems, Screen.width * 0.5f, cy + 46 * s, s, WithA(Pink, a), PixelTextAlign.Center);
                    DrawText("TIEMPO " + GameProgress.FormatTime(completedTime), Screen.width * 0.5f, cy + 62 * s, s, WithA(Lavender, a), PixelTextAlign.Center);
                    DrawText("MUERTES " + completedDeaths, Screen.width * 0.5f, cy + 78 * s, s, WithA(Lavender, a), PixelTextAlign.Center);
                }
                else
                {
                    DrawText("¡NIVEL COMPLETADO!", Screen.width * 0.5f, cy, s * 2f, WithA(Gold, a), PixelTextAlign.Center);
                    DrawText("GEMAS " + completedGems + "/" + LevelSession.TotalGems, Screen.width * 0.5f, cy + 30 * s, s, WithA(Pink, a), PixelTextAlign.Center);
                    DrawText("TIEMPO " + GameProgress.FormatTime(completedTime), Screen.width * 0.5f, cy + 44 * s, s, WithA(Lavender, a), PixelTextAlign.Center);
                    DrawText("MUERTES " + completedDeaths, Screen.width * 0.5f, cy + 58 * s, s, WithA(Lavender, a), PixelTextAlign.Center);
                }
            }
        }

        /// <summary>Vista táctica: oscurece lo que queda fuera de la sala y muestra la etiqueta.</summary>
        void DrawTacticalOverlay(float s)
        {
            LevelDirector d = LevelDirector.Instance;
            RoomCamera rc = d != null ? d.roomCamera : null;
            if (rc == null || !rc.HasRoom) return;
            float a = rc.TacticalAmount;
            if (a <= 0.01f) return;
            Camera cam = rc.Cam;
            Rect room = rc.CurrentRoomRect;
            Vector3 bl = cam.WorldToScreenPoint(new Vector3(room.xMin, room.yMin, 0f));
            Vector3 tr = cam.WorldToScreenPoint(new Vector3(room.xMax, room.yMax, 0f));
            // IMGUI tiene el origen arriba a la izquierda.
            float x0 = Mathf.Clamp(bl.x, 0f, Screen.width), x1 = Mathf.Clamp(tr.x, 0f, Screen.width);
            float y0 = Mathf.Clamp(Screen.height - tr.y, 0f, Screen.height), y1 = Mathf.Clamp(Screen.height - bl.y, 0f, Screen.height);
            Color old = GUI.color;
            GUI.color = WithA(Shadow, 0.6f * a);
            GUI.DrawTexture(new Rect(0, 0, Screen.width, y0), Texture2D.whiteTexture);
            GUI.DrawTexture(new Rect(0, y1, Screen.width, Screen.height - y1), Texture2D.whiteTexture);
            GUI.DrawTexture(new Rect(0, y0, x0, y1 - y0), Texture2D.whiteTexture);
            GUI.DrawTexture(new Rect(x1, y0, Screen.width - x1, y1 - y0), Texture2D.whiteTexture);
            GUI.color = old;
            DrawText("VISTA TÁCTICA", Screen.width - 8 * s, 8 * s, s, WithA(Gold, a), PixelTextAlign.Right);
        }

        static float Fade(float t, float fadeIn, float hold, float fadeOut)
        {
            if (t < 0f) return 0f;
            if (t < fadeIn) return t / fadeIn;
            if (t < fadeIn + hold) return 1f;
            return Mathf.Clamp01(1f - (t - fadeIn - hold) / fadeOut);
        }

        static Color WithA(Color c, float a)
        {
            c.a *= a;
            return c;
        }

        public void DrawText(string text, float x, float y, float scale, Color color, PixelTextAlign align)
        {
            if (string.IsNullOrEmpty(text)) return;
            float w = font.MeasureWidthPx(text) * scale;
            float sx = align == PixelTextAlign.Center ? x - w * 0.5f : (align == PixelTextAlign.Right ? x - w : x);
            sx = Mathf.Round(sx);
            y = Mathf.Round(y);
            // sombra de 1 pixel
            Color sh = Shadow;
            sh.a *= color.a;
            DrawRun(text, sx + scale, y + scale, scale, sh);
            DrawRun(text, sx, y, scale, color);
        }

        void DrawRun(string text, float sx, float y, float scale, Color color)
        {
            for (int i = 0; i < text.Length; i++)
            {
                Sprite g = font.GetGlyph(text[i]);
                if (g == null) continue;
                Rect r = new Rect(sx + i * font.advance * scale, y, font.cellWidth * scale, font.cellHeight * scale);
                DrawSprite(g, r, color);
            }
        }

        static void DrawSprite(Sprite sp, Rect r, Color color)
        {
            if (sp == null || sp.texture == null) return;
            Texture2D tex = sp.texture;
            Rect tr = sp.textureRect;
            Rect uv = new Rect(tr.x / tex.width, tr.y / tex.height, tr.width / tex.width, tr.height / tex.height);
            Color old = GUI.color;
            GUI.color = color;
            GUI.DrawTextureWithTexCoords(r, tex, uv, true);
            GUI.color = old;
        }
    }
}
