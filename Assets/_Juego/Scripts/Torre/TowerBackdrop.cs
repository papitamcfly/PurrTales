using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Fondos de interior de la Torre: un parallax por zona (A–F). Muestra el de la zona de la sala actual
    /// con un fundido corto al cambiar de zona.
    /// </summary>
    public class TowerBackdrop : MonoBehaviour
    {
        [System.Serializable]
        public class Zone
        {
            public string letter;
            public GameObject root;
            public SpriteRenderer[] renderers;
            [System.NonSerialized] public float[] baseAlpha;
        }

        public Zone[] zones;
        public float fadeTime = 0.35f;
        [Tooltip("Salas con un fondo distinto al de su zona (la azotea usa el cielo abierto).")]
        public string[] overrideRooms = new string[0];
        public string[] overrideZones = new string[0];

        string current;
        float switchedAt = -9f;
        Zone previous;

        void Start()
        {
            if (zones == null) return;
            for (int i = 0; i < zones.Length; i++)
            {
                Zone z = zones[i];
                if (z == null) continue;
                if (z.renderers != null)
                {
                    z.baseAlpha = new float[z.renderers.Length];
                    for (int k = 0; k < z.renderers.Length; k++) z.baseAlpha[k] = z.renderers[k] != null ? z.renderers[k].color.a : 1f;
                }
                if (z.root != null) z.root.SetActive(i == 0);
            }
            if (zones.Length > 0) current = zones[0].letter;
        }

        void LateUpdate()
        {
            LevelDirector d = LevelDirector.Instance;
            string want = d != null && d.CurrentRoom != null ? d.CurrentRoom.zoneLetter : current;
            if (d != null && d.CurrentRoom != null)
                for (int i = 0; i < overrideRooms.Length && i < overrideZones.Length; i++)
                    if (overrideRooms[i] == d.CurrentRoom.roomId) want = overrideZones[i];
            if (!string.IsNullOrEmpty(want) && want != current)
            {
                previous = Find(current);
                current = want;
                switchedAt = Time.time;
                Zone z = Find(current);
                if (z != null && z.root != null) z.root.SetActive(true);
            }
            float k = Mathf.Clamp01((Time.time - switchedAt) / Mathf.Max(0.01f, fadeTime));
            Zone cur = Find(current);
            if (cur != null) SetAlpha(cur, k);
            if (previous != null && previous != cur)
            {
                SetAlpha(previous, 1f - k);
                if (k >= 1f && previous.root != null) { previous.root.SetActive(false); previous = null; }
            }
        }

        Zone Find(string letter)
        {
            if (zones == null) return null;
            for (int i = 0; i < zones.Length; i++) if (zones[i] != null && zones[i].letter == letter) return zones[i];
            return null;
        }

        static void SetAlpha(Zone z, float a)
        {
            if (z.renderers == null) return;
            for (int i = 0; i < z.renderers.Length; i++)
            {
                SpriteRenderer sr = z.renderers[i];
                if (sr == null) continue;
                float target = a * (z.baseAlpha != null && i < z.baseAlpha.Length ? z.baseAlpha[i] : 1f);
                Color c = sr.color;
                if (Mathf.Abs(c.a - target) > 0.001f) { c.a = target; sr.color = c; }
            }
        }
    }
}
