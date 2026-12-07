using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    public enum PixelTextAlign
    {
        Left,
        Center,
        Right
    }

    /// <summary>
    /// Texto pixel-art con <see cref="BitmapFont"/> usando SpriteRenderers hijos (uno por glifo).
    /// El pivote del objeto es el centro vertical de la primera línea; horizontalmente depende de la alineación.
    /// Los glifos se generan al iniciar el juego (en el editor se ve un gizmo con el área del texto).
    /// </summary>
    public class PixelText : MonoBehaviour
    {
        public BitmapFont font;
        [TextArea] public string text = "TEXTO";
        public Color color = Color.white;
        public PixelTextAlign alignment = PixelTextAlign.Center;
        public int sortingOrder = 20;
        public Material material;
        [Tooltip("Píxeles extra entre líneas.")]
        public int lineSpacing = 1;

        readonly List<SpriteRenderer> glyphRenderers = new List<SpriteRenderer>();
        bool built;

        void Awake()
        {
            Rebuild();
        }

        public void SetText(string value)
        {
            if (built && value == text) return;
            text = value;
            Rebuild();
        }

        public void SetColor(Color value)
        {
            color = value;
            for (int i = 0; i < glyphRenderers.Count; i++) glyphRenderers[i].color = value;
        }

        public void SetSortingOrder(int order)
        {
            sortingOrder = order;
            for (int i = 0; i < glyphRenderers.Count; i++) glyphRenderers[i].sortingOrder = order;
        }

        public void Rebuild()
        {
            built = true;
            AdoptExistingGlyphs();
            if (font == null) return;

            string[] lines = (text ?? string.Empty).Split('\n');
            float ppu = font.pixelsPerUnit;
            int used = 0;

            for (int li = 0; li < lines.Length; li++)
            {
                string line = lines[li];
                int widthPx = font.MeasureWidthPx(line);
                int startX;
                if (alignment == PixelTextAlign.Center) startX = -Mathf.FloorToInt(widthPx * 0.5f);
                else if (alignment == PixelTextAlign.Right) startX = -widthPx;
                else startX = 0;

                // Celda con pivote arriba-izquierda: la parte superior de la línea queda a +cellHeight/2.
                int topY = font.cellHeight / 2 - li * (font.cellHeight + lineSpacing);

                for (int ci = 0; ci < line.Length; ci++)
                {
                    Sprite glyph = font.GetGlyph(line[ci]);
                    if (glyph == null) continue;

                    SpriteRenderer sr = GetRenderer(used++);
                    sr.sprite = glyph;
                    sr.color = color;
                    sr.sortingOrder = sortingOrder;
                    if (material != null) sr.sharedMaterial = material;
                    sr.transform.localPosition = new Vector3((startX + ci * font.advance) / ppu, topY / ppu, 0f);
                    sr.enabled = true;
                }
            }

            for (int i = used; i < glyphRenderers.Count; i++) glyphRenderers[i].enabled = false;
        }

        /// <summary>
        /// Al clonar un texto ya construido (Instantiate), los glifos hijos vienen copiados pero la lista está vacía:
        /// sin esto se quedaban dibujadas las letras viejas debajo de las nuevas (texto encimado).
        /// </summary>
        void AdoptExistingGlyphs()
        {
            if (glyphRenderers.Count > 0) return;
            for (int i = 0; i < transform.childCount; i++)
            {
                Transform c = transform.GetChild(i);
                if (c.name != "g") continue;
                var sr = c.GetComponent<SpriteRenderer>();
                if (sr != null) glyphRenderers.Add(sr);
            }
        }

        SpriteRenderer GetRenderer(int index)
        {
            while (glyphRenderers.Count <= index)
            {
                var go = new GameObject("g");
                go.transform.SetParent(transform, false);
                glyphRenderers.Add(go.AddComponent<SpriteRenderer>());
            }
            return glyphRenderers[index];
        }

        void OnDrawGizmos()
        {
            if (font == null || Application.isPlaying) return;
            string[] lines = (text ?? string.Empty).Split('\n');
            int maxW = 0;
            for (int i = 0; i < lines.Length; i++) maxW = Mathf.Max(maxW, font.MeasureWidthPx(lines[i]));
            float w = maxW / font.pixelsPerUnit;
            float h = (lines.Length * (font.cellHeight + lineSpacing)) / font.pixelsPerUnit;
            float cx = alignment == PixelTextAlign.Center ? 0f : (alignment == PixelTextAlign.Left ? w * 0.5f : -w * 0.5f);
            float top = font.cellHeight * 0.5f / font.pixelsPerUnit;
            Gizmos.color = new Color(1f, 1f, 1f, 0.4f);
            Gizmos.DrawWireCube(transform.position + new Vector3(cx, top - h * 0.5f, 0f), new Vector3(w, h, 0f));
        }
    }
}
