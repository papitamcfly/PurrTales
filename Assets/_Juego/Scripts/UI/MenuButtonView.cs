using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Botón pixel-art: fondo 9-slice (UI_Botones_9slice: normal, seleccionado, presionado, deshabilitado)
    /// con etiqueta <see cref="PixelText"/>.
    /// </summary>
    public class MenuButtonView : MonoBehaviour
    {
        public SpriteRenderer background;
        public PixelText label;

        [Header("Sprites (UI_Botones_9slice)")]
        public Sprite normalSprite;
        public Sprite selectedSprite;
        public Sprite pressedSprite;
        public Sprite disabledSprite;

        [Header("Colores del texto")]
        public Color normalTextColor = new Color(0.86f, 0.84f, 0.91f);
        public Color selectedTextColor = new Color(1f, 0.95f, 0.66f);
        public Color disabledTextColor = new Color(0.47f, 0.42f, 0.55f);

        public bool interactable = true;

        public void SetVisual(bool selected, bool pressed)
        {
            Sprite s;
            Color c;
            if (!interactable)
            {
                s = disabledSprite != null ? disabledSprite : normalSprite;
                c = disabledTextColor;
            }
            else if (pressed)
            {
                s = pressedSprite != null ? pressedSprite : selectedSprite;
                c = selectedTextColor;
            }
            else if (selected)
            {
                s = selectedSprite;
                c = selectedTextColor;
            }
            else
            {
                s = normalSprite;
                c = normalTextColor;
            }

            if (background != null && s != null)
            {
                Vector2 size = background.size;
                background.sprite = s;
                background.size = size; // conservar tamaño 9-slice al cambiar de sprite
            }
            if (label != null) label.SetColor(c);
        }

        public void SetLabel(string text)
        {
            if (label != null) label.SetText(text);
        }

        public bool Contains(Vector2 worldPoint)
        {
            if (background == null) return false;
            Bounds b = background.bounds;
            return worldPoint.x >= b.min.x && worldPoint.x <= b.max.x && worldPoint.y >= b.min.y && worldPoint.y <= b.max.y;
        }

        /// <summary>Borde izquierdo y centro vertical (para colocar el cursor).</summary>
        public Vector3 LeftAnchor
        {
            get
            {
                if (background == null) return transform.position;
                Bounds b = background.bounds;
                return new Vector3(b.min.x, b.center.y, transform.position.z);
            }
        }
    }
}
