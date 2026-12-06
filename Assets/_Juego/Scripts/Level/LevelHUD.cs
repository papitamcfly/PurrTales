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

        public void Toast(string main, string sub, float seconds)
        {
            toastMain = main;
            toastSub = sub;
            toastAt = Time.unscaledTime;
            toastDuration = seconds;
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
            DrawText("R REINTENTAR - ESC MAPA", x, Screen.height - 16 * s, s, new Color(Dim.r, Dim.g, Dim.b, 0.6f), PixelTextAlign.Left);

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
                float a = Mathf.Clamp01((now - completedAt) / 0.4f);
                Rect panel = new Rect(Screen.width * 0.5f - 120 * s, Screen.height * 0.5f - 46 * s, 240 * s, 92 * s);
                Color old = GUI.color;
                GUI.color = WithA(Shadow, 0.85f * a);
                GUI.DrawTexture(panel, Texture2D.whiteTexture);
                GUI.color = old;
                float cy = panel.y + 10 * s;
                DrawText("¡NIVEL COMPLETADO!", Screen.width * 0.5f, cy, s * 2f, WithA(Gold, a), PixelTextAlign.Center);
                DrawText("GEMAS " + completedGems + "/" + LevelSession.TotalGems, Screen.width * 0.5f, cy + 30 * s, s, WithA(Pink, a), PixelTextAlign.Center);
                DrawText("TIEMPO " + GameProgress.FormatTime(completedTime), Screen.width * 0.5f, cy + 44 * s, s, WithA(Lavender, a), PixelTextAlign.Center);
                DrawText("MUERTES " + completedDeaths, Screen.width * 0.5f, cy + 58 * s, s, WithA(Lavender, a), PixelTextAlign.Center);
            }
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

        void DrawText(string text, float x, float y, float scale, Color color, PixelTextAlign align)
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
