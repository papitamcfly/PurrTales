using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Gotera: la gota se forma en el techo, cae <see cref="fallDistance"/> unidades y salpica en el piso.
    /// Solo decorativa (no mata). fallDistance la calcula el constructor del nivel.
    /// </summary>
    public class DripEmitter : MonoBehaviour
    {
        public SpriteRenderer dropRenderer;
        [Tooltip("N1_Gota: 0-2 formándose, 3 cayendo, 4-6 salpicadura.")]
        public Sprite[] frames;
        public float fallDistance = 4f;
        public Vector2 interval = new Vector2(1.2f, 3.5f);
        public float gravity = 30f;

        enum Phase { Waiting, Forming, Falling, Splash }
        Phase phase = Phase.Waiting;
        float t0;
        float nextAt;
        float y;
        float vy;

        void Awake()
        {
            if (dropRenderer == null) dropRenderer = GetComponentInChildren<SpriteRenderer>();
            if (dropRenderer != null) dropRenderer.enabled = false;
            nextAt = Time.time + Random.Range(0f, interval.y);
        }

        void Update()
        {
            if (dropRenderer == null || frames == null || frames.Length < 7) return;
            switch (phase)
            {
                case Phase.Waiting:
                    if (Time.time >= nextAt) { phase = Phase.Forming; t0 = Time.time; dropRenderer.enabled = true; SetY(0f); }
                    break;
                case Phase.Forming:
                {
                    int i = Mathf.FloorToInt((Time.time - t0) / 0.22f);
                    if (i > 2) { phase = Phase.Falling; vy = 0f; y = 0f; dropRenderer.sprite = frames[3]; }
                    else dropRenderer.sprite = frames[i];
                    break;
                }
                case Phase.Falling:
                    vy += gravity * Time.deltaTime;
                    y += vy * Time.deltaTime;
                    if (y >= fallDistance)
                    {
                        phase = Phase.Splash; t0 = Time.time; SetY(fallDistance);
                        GameAudio.PlayAt("drip", dropRenderer.transform.position, 0.5f);
                    }
                    else SetY(y);
                    break;
                case Phase.Splash:
                {
                    int i = 4 + Mathf.FloorToInt((Time.time - t0) / 0.07f);
                    if (i > 6)
                    {
                        dropRenderer.enabled = false;
                        phase = Phase.Waiting;
                        nextAt = Time.time + Random.Range(interval.x, interval.y);
                    }
                    else dropRenderer.sprite = frames[i];
                    break;
                }
            }
        }

        void SetY(float down)
        {
            // Los cuadros de formación cuelgan del techo (pivote arriba); la salpicadura toca el piso.
            dropRenderer.transform.localPosition = new Vector3(0f, -down - 0.5f, 0f);
        }
    }
}
