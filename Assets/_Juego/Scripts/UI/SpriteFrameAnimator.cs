using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Animación simple por cuadros sobre un SpriteRenderer (fondos animados, cursores, nodos...).
    /// Usa tiempo sin escala por defecto para que funcione en menús pausados.
    /// </summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public class SpriteFrameAnimator : MonoBehaviour
    {
        public Sprite[] frames;
        public float frameDuration = 0.12f;
        public bool loop = true;
        public bool useUnscaledTime = true;
        public bool randomStartFrame;

        SpriteRenderer sr;
        int index;
        float timer;

        public int FrameIndex { get { return index; } }

        void Awake()
        {
            sr = GetComponent<SpriteRenderer>();
            if (randomStartFrame && frames != null && frames.Length > 0) index = Random.Range(0, frames.Length);
            Apply();
        }

        public void SetFrames(Sprite[] newFrames, float duration, bool restart)
        {
            frames = newFrames;
            frameDuration = duration;
            if (restart)
            {
                index = 0;
                timer = 0f;
            }
            else if (frames != null && frames.Length > 0)
            {
                index %= frames.Length;
            }
            Apply();
        }

        void Update()
        {
            if (frames == null || frames.Length <= 1 || frameDuration <= 0f) return;
            timer += useUnscaledTime ? Time.unscaledDeltaTime : Time.deltaTime;
            while (timer >= frameDuration)
            {
                timer -= frameDuration;
                if (index + 1 < frames.Length) index++;
                else if (loop) index = 0;
            }
            Apply();
        }

        void Apply()
        {
            if (sr == null) sr = GetComponent<SpriteRenderer>();
            if (frames != null && frames.Length > 0 && sr != null) sr.sprite = frames[Mathf.Clamp(index, 0, frames.Length - 1)];
        }
    }
}
