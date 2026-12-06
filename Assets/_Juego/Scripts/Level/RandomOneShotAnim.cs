using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Reproduce una animación corta cada cierto tiempo al azar (burbujas del ácido, destellos de cristal).
    /// Entre reproducciones el sprite queda oculto.
    /// </summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public class RandomOneShotAnim : MonoBehaviour
    {
        public Sprite[] frames;
        public float frameDuration = 0.08f;
        public Vector2 interval = new Vector2(1.5f, 4f);
        [Tooltip("Desplazamiento horizontal al azar en cada reproducción (unidades).")]
        public float jitterX = 0.3f;

        SpriteRenderer sr;
        Vector3 home;
        float nextAt;
        float startedAt = -99f;

        void Awake()
        {
            sr = GetComponent<SpriteRenderer>();
            home = transform.localPosition;
            sr.enabled = false;
            nextAt = Time.time + Random.Range(0f, interval.y);
        }

        void Update()
        {
            if (frames == null || frames.Length == 0) return;
            if (Time.time >= nextAt && startedAt < 0f)
            {
                startedAt = Time.time;
                transform.localPosition = home + new Vector3(Random.Range(-jitterX, jitterX), 0f, 0f);
                sr.enabled = true;
            }
            if (startedAt < 0f) return;
            int i = Mathf.FloorToInt((Time.time - startedAt) / frameDuration);
            if (i >= frames.Length)
            {
                sr.enabled = false;
                startedAt = -99f;
                nextAt = Time.time + Random.Range(interval.x, interval.y);
                return;
            }
            sr.sprite = frames[i];
        }
    }
}
