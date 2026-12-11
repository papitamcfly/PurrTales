using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Dibujo de interfaz en pantalla (IMGUI) con la fuente pixel: texto con sombra, paneles y la pantalla de
    /// CONTROLES que comparten el menú principal y el menú de pausa.
    /// </summary>
    public static class PixelGUI
    {
        public static readonly Color Gold = new Color(1f, 0.945f, 0.659f, 1f);
        public static readonly Color Lavender = new Color(0.863f, 0.839f, 0.91f, 1f);
        public static readonly Color Dim = new Color(0.643f, 0.608f, 0.71f, 1f);
        public static readonly Color Shade = new Color(0.067f, 0.02f, 0.137f, 1f);
        public static readonly Color Arcane = new Color(0.72f, 0.5f, 1f, 1f);
        public static readonly Color Blue = new Color(0.47f, 0.78f, 1f, 1f);
        public static readonly Color Orange = new Color(1f, 0.7f, 0.35f, 1f);
        static readonly Color ShadowCol = new Color(0f, 0f, 0f, 0.6f);

        /// <summary>Escala entera para que un pixel del arte mida lo mismo a cualquier resolución.</summary>
        public static float Scale(float referenceHeight)
        {
            return Mathf.Max(1f, Mathf.Round(Screen.height / Mathf.Max(100f, referenceHeight)));
        }

        public static float Measure(BitmapFont font, string text, float scale)
        {
            return font == null || string.IsNullOrEmpty(text) ? 0f : font.MeasureWidthPx(text) * scale;
        }

        public static void DrawText(BitmapFont font, string text, float x, float y, float scale, Color color, PixelTextAlign align)
        {
            if (font == null || string.IsNullOrEmpty(text)) return;
            float w = font.MeasureWidthPx(text) * scale;
            float sx = align == PixelTextAlign.Center ? x - w * 0.5f : (align == PixelTextAlign.Right ? x - w : x);
            sx = Mathf.Round(sx);
            y = Mathf.Round(y);
            Color sh = ShadowCol;
            sh.a *= color.a;
            Run(font, text, sx + scale, y + scale, scale, sh);
            Run(font, text, sx, y, scale, color);
        }

        static void Run(BitmapFont font, string text, float sx, float y, float scale, Color color)
        {
            for (int i = 0; i < text.Length; i++)
            {
                Sprite g = font.GetGlyph(text[i]);
                if (g == null || g.texture == null) continue;
                Rect r = new Rect(sx + i * font.advance * scale, y, font.cellWidth * scale, font.cellHeight * scale);
                Texture2D tex = g.texture;
                Rect tr = g.textureRect;
                Rect uv = new Rect(tr.x / tex.width, tr.y / tex.height, tr.width / tex.width, tr.height / tex.height);
                Color old = GUI.color;
                GUI.color = color;
                GUI.DrawTextureWithTexCoords(r, tex, uv, true);
                GUI.color = old;
            }
        }

        public static void Fill(Rect r, Color c)
        {
            Color old = GUI.color;
            GUI.color = c;
            GUI.DrawTexture(r, Texture2D.whiteTexture);
            GUI.color = old;
        }

        /// <summary>Panel oscuro con marco de un pixel.</summary>
        public static void Panel(Rect r, float s, Color frame)
        {
            Fill(r, new Color(Shade.r, Shade.g, Shade.b, 0.96f));
            Fill(new Rect(r.x, r.y, r.width, s), frame);
            Fill(new Rect(r.x, r.yMax - s, r.width, s), frame);
            Fill(new Rect(r.x, r.y, s, r.height), frame);
            Fill(new Rect(r.xMax - s, r.y, s, r.height), frame);
        }

        static readonly string[,] Controls =
        {
            { "MOVERSE",           "A / D  O  FLECHAS",     "STICK IZQ. / CRUCETA" },
            { "SALTAR",            "ESPACIO (MANTENER)",    "A" },
            { "DASH (8 DIREC.)",   "SHIFT + DIRECCIÓN",     "RB / X + DIRECCIÓN" },
            { "WAVEDASH",          "DASH DIAG. ABAJO+SALTO", "RB/X DIAG. ABAJO + A" },
            { "PORTAL AZUL",       "CLIC IZQUIERDO",        "LT" },
            { "PORTAL NARANJA",    "CLIC DERECHO",          "RT" },
            { "APUNTAR",           "MOUSE",                 "STICK DERECHO" },
            { "VISTA TÁCTICA",     "TAB (MANTENER)",        "R3 (MANTENER)" },
            { "REINTENTAR SALA",   "R",                     "Y" },
            { "PAUSA",             "ESC",                   "START" },
        };

        /// <summary>
        /// Pantalla de CONTROLES (teclado y control). <paramref name="alpha"/> para aparecer con fundido.
        /// </summary>
        public static void DrawControls(BitmapFont font, float s, float alpha, string footer)
        {
            if (font == null) return;
            Fill(new Rect(0, 0, Screen.width, Screen.height), new Color(Shade.r, Shade.g, Shade.b, 0.75f * alpha));

            int rows = Controls.GetLength(0);
            float colA = 96f, colB = 136f, colC = 124f;
            float w = (colA + colB + colC + 16f) * s;
            float h = (44f + rows * 13f + 10f) * s;
            Rect panel = new Rect(Mathf.Round(Screen.width * 0.5f - w * 0.5f), Mathf.Round(Screen.height * 0.5f - h * 0.5f), w, h);
            Panel(panel, s, new Color(Arcane.r, Arcane.g, Arcane.b, 0.85f * alpha));

            float cx = Screen.width * 0.5f;
            DrawText(font, "CONTROLES", cx, panel.y + 6f * s, s * 2f, Fade(Gold, alpha), PixelTextAlign.Center);

            float x0 = panel.x + 8f * s;
            float xB = x0 + colA * s;
            float xC = xB + colB * s;
            float y = panel.y + 30f * s;
            DrawText(font, "TECLADO / MOUSE", xB, y, s, Fade(Blue, alpha), PixelTextAlign.Left);
            DrawText(font, "CONTROL", xC, y, s, Fade(Orange, alpha), PixelTextAlign.Left);
            y += 12f * s;
            for (int i = 0; i < rows; i++)
            {
                if (i % 2 == 0) Fill(new Rect(panel.x + 4f * s, y - 2f * s, panel.width - 8f * s, 12f * s), new Color(1f, 1f, 1f, 0.04f * alpha));
                DrawText(font, Controls[i, 0], x0, y, s, Fade(Gold, alpha), PixelTextAlign.Left);
                DrawText(font, Controls[i, 1], xB, y, s, Fade(Lavender, alpha), PixelTextAlign.Left);
                DrawText(font, Controls[i, 2], xC, y, s, Fade(Lavender, alpha), PixelTextAlign.Left);
                y += 13f * s;
            }
            if (!string.IsNullOrEmpty(footer))
                DrawText(font, footer, cx, panel.yMax + 5f * s, s, Fade(Dim, alpha), PixelTextAlign.Center);
        }

        public static Color Fade(Color c, float a)
        {
            c.a *= a;
            return c;
        }
    }
}
