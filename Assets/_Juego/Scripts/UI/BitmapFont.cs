using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Fuente bitmap monoespaciada (UI_Fuente_5x7: celdas de 6x10 px, 16 caracteres por fila).
    /// Los glifos son los sprites recortados de la textura, en el mismo orden que <see cref="characters"/>.
    /// </summary>
    [CreateAssetMenu(fileName = "Fuente_Pixel", menuName = "Purr-tales/Bitmap Font")]
    public class BitmapFont : ScriptableObject
    {
        [Tooltip("Caracteres en el orden de los glifos. El último es el espacio.")]
        public string characters = "ABCDEFGHIJKLMNÑOPQRSTUVWXYZÁÉÍÓÚ0123456789.,:!¡?¿-+/()%'x ";
        public Sprite[] glyphs;
        public int cellWidth = 6;
        public int cellHeight = 10;
        [Tooltip("Avance horizontal por carácter en píxeles.")]
        public int advance = 6;
        public float pixelsPerUnit = 16f;

        Dictionary<char, Sprite> map;

        void OnEnable()
        {
            map = null;
        }

        void BuildMap()
        {
            map = new Dictionary<char, Sprite>();
            if (glyphs == null || characters == null) return;
            int n = Mathf.Min(glyphs.Length, characters.Length);
            for (int i = 0; i < n; i++)
            {
                char c = characters[i];
                if (c == 'x' && map.ContainsKey('X')) continue; // la 'x' del final es el signo de multiplicar
                if (!map.ContainsKey(c)) map[c] = glyphs[i];
            }
        }

        /// <summary>Sprite del carácter (null para espacio o carácter no soportado).</summary>
        public Sprite GetGlyph(char c)
        {
            if (map == null) BuildMap();
            if (c == ' ') return null;
            Sprite s;
            if (map.TryGetValue(c, out s)) return s;
            if (map.TryGetValue(char.ToUpperInvariant(c), out s)) return s;
            return null;
        }

        public int MeasureWidthPx(string line)
        {
            if (string.IsNullOrEmpty(line)) return 0;
            return line.Length * advance - (advance - (cellWidth - 1));
        }
    }
}
