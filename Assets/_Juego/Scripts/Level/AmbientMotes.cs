using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Motas de luz / esporas que flotan alrededor de la cámara. El color cambia con la sala
    /// (LevelDirector llama a SetTint). Las que salen de la vista reaparecen del otro lado.
    /// </summary>
    public class AmbientMotes : MonoBehaviour
    {
        public Camera viewCamera;
        public Sprite[] frames;
        public int count = 26;
        public Material material;
        public int sortingOrder = 40;
        public float drift = 0.35f;
        public Color tint = new Color(0.55f, 0.95f, 1f, 1f);

        SpriteRenderer[] motes;
        Vector2[] vel;
        float[] phase;
        Color current;
        Color targetTint;

        void Start()
        {
            if (viewCamera == null) viewCamera = Camera.main;
            current = targetTint = tint;
            motes = new SpriteRenderer[count];
            vel = new Vector2[count];
            phase = new float[count];
            Rect r = View();
            for (int i = 0; i < count; i++)
            {
                var go = new GameObject("Mota_" + i);
                go.transform.SetParent(transform, false);
                var sr = go.AddComponent<SpriteRenderer>();
                if (material != null) sr.sharedMaterial = material;
                sr.sortingOrder = sortingOrder;
                if (frames != null && frames.Length > 0) sr.sprite = frames[0];
                go.transform.position = new Vector3(Random.Range(r.xMin, r.xMax), Random.Range(r.yMin, r.yMax), 0f);
                float s = Random.Range(0.6f, 1.1f);
                go.transform.localScale = new Vector3(s, s, 1f);
                motes[i] = sr;
                vel[i] = Random.insideUnitCircle * drift;
                phase[i] = Random.value * 10f;
            }
        }

        public void SetTint(Color c)
        {
            targetTint = c;
        }

        Rect View()
        {
            if (viewCamera == null) return new Rect(-12, -7, 24, 14);
            float h = viewCamera.orthographicSize;
            float w = h * viewCamera.aspect;
            Vector3 p = viewCamera.transform.position;
            return new Rect(p.x - w - 1f, p.y - h - 1f, (w + 1f) * 2f, (h + 1f) * 2f);
        }

        void LateUpdate()
        {
            if (motes == null) return;
            current = Color.Lerp(current, targetTint, Time.deltaTime * 1.5f);
            Rect r = View();
            float t = Time.time;
            for (int i = 0; i < motes.Length; i++)
            {
                Transform tr = motes[i].transform;
                Vector2 wander = new Vector2(Mathf.Sin(t * 0.7f + phase[i]), Mathf.Cos(t * 0.5f + phase[i] * 1.3f)) * 0.25f;
                Vector3 p = tr.position + (Vector3)((vel[i] + wander) * Time.deltaTime);
                if (p.x < r.xMin) p.x += r.width; else if (p.x > r.xMax) p.x -= r.width;
                if (p.y < r.yMin) p.y += r.height; else if (p.y > r.yMax) p.y -= r.height;
                tr.position = p;
                float tw = 0.5f + 0.5f * Mathf.Sin(t * 2.2f + phase[i] * 3f);
                Color c = current;
                c.a = 0.25f + 0.6f * tw;
                motes[i].color = c;
                if (frames != null && frames.Length > 0)
                    motes[i].sprite = frames[Mathf.Clamp(Mathf.FloorToInt(tw * frames.Length), 0, frames.Length - 1)];
            }
        }
    }
}
