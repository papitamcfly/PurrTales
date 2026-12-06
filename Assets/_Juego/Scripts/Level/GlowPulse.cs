using UnityEngine;

namespace PurrTales
{
    /// <summary>Halo de luz falso (sprite suave semitransparente) que respira: escala y alfa oscilan.</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public class GlowPulse : MonoBehaviour
    {
        public float baseAlpha = 0.35f;
        public float alphaAmplitude = 0.12f;
        public float scaleAmplitude = 0.08f;
        public float speed = 1.6f;
        public bool randomPhase = true;

        SpriteRenderer sr;
        Vector3 baseScale;
        float phase;

        void Awake()
        {
            sr = GetComponent<SpriteRenderer>();
            baseScale = transform.localScale;
            phase = randomPhase ? Random.value * 10f : 0f;
        }

        void Update()
        {
            float s = Mathf.Sin((Time.time + phase) * speed);
            Color c = sr.color;
            c.a = Mathf.Clamp01(baseAlpha + s * alphaAmplitude);
            sr.color = c;
            transform.localScale = baseScale * (1f + s * scaleAmplitude);
        }
    }
}
