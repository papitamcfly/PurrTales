using UnityEngine;

namespace PurrTales
{
    /// <summary>Base de las piezas que vuelven a su estado inicial al entrar a la sala o al reaparecer.</summary>
    public abstract class TowerPiece : MonoBehaviour
    {
        [Tooltip("Rectángulo de la sala a la que pertenece la pieza (lo pone el constructor).")]
        public Rect roomRect;

        /// <summary>El gato está vivo y dentro de la sala de esta pieza (sin sala asignada cuenta como sí).</summary>
        protected bool PlayerInRoom()
        {
            if (roomRect.width <= 0f || roomRect.height <= 0f) return HazardUtil.LivePlayer != null;
            Vector2 p;
            return HazardUtil.TryPlayerPosition(out p) && roomRect.Contains(p);
        }

        protected virtual void OnEnable() { TowerLevel.Restarted += OnRestart; }
        protected virtual void OnDisable() { TowerLevel.Restarted -= OnRestart; }
        protected virtual void OnRestart() { }

        protected static TowerLevel.Spec S { get { return TowerLevel.S; } }
        protected static float T { get { return TowerLevel.T; } }

        /// <summary>Cuadro de una animación en bucle (reloj del juego).</summary>
        protected static Sprite Frame(Sprite[] frames, float fps)
        {
            if (frames == null || frames.Length == 0) return null;
            return frames[Mathf.FloorToInt(Time.time * fps) % frames.Length];
        }

        protected static Sprite FrameAt(Sprite[] frames, float time, float fps, bool loop)
        {
            if (frames == null || frames.Length == 0) return null;
            int i = Mathf.FloorToInt(Mathf.Max(0f, time) * fps);
            return frames[loop ? i % frames.Length : Mathf.Min(i, frames.Length - 1)];
        }

        protected static void SetFrame(SpriteRenderer sr, Sprite s)
        {
            if (sr != null && s != null && sr.sprite != s) sr.sprite = s;
        }

        protected static void SetAll(SpriteRenderer[] srs, Sprite s)
        {
            if (srs == null || s == null) return;
            for (int i = 0; i < srs.Length; i++) if (srs[i] != null && srs[i].sprite != s) srs[i].sprite = s;
        }

        protected static void TintAll(SpriteRenderer[] srs, Color c)
        {
            if (srs == null) return;
            for (int i = 0; i < srs.Length; i++) if (srs[i] != null) srs[i].color = c;
        }

        protected static bool PlayerBounds(out Bounds b)
        {
            return HazardUtil.TryPlayerBounds(out b);
        }

        protected static bool Overlaps(Bounds b, Rect r)
        {
            return b.max.x > r.xMin && b.min.x < r.xMax && b.max.y > r.yMin && b.min.y < r.yMax;
        }
    }
}
