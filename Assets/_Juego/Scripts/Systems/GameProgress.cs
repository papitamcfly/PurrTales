using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Progreso guardado en PlayerPrefs: niveles completados (desbloquean el siguiente) y mejores marcas.
    /// </summary>
    public static class GameProgress
    {
        const string Prefix = "PurrTales.";

        static string Key(int level, string field)
        {
            return Prefix + "Nivel" + level + "." + field;
        }

        public static bool IsCompleted(int level)
        {
            return PlayerPrefs.GetInt(Key(level, "Completado"), 0) == 1;
        }

        /// <summary>El nivel 1 siempre está disponible; los demás se desbloquean al completar el anterior.</summary>
        public static bool IsUnlocked(int level)
        {
            return level <= 1 || IsCompleted(level - 1);
        }

        /// <summary>Mejor cantidad de gemas (0 si nunca se completó).</summary>
        public static int BestGems(int level)
        {
            return PlayerPrefs.GetInt(Key(level, "Gemas"), 0);
        }

        /// <summary>Menor cantidad de muertes (-1 si nunca se completó).</summary>
        public static int BestDeaths(int level)
        {
            return PlayerPrefs.GetInt(Key(level, "Muertes"), -1);
        }

        /// <summary>Mejor tiempo en segundos (-1 si nunca se completó).</summary>
        public static float BestTime(int level)
        {
            return PlayerPrefs.GetFloat(Key(level, "Tiempo"), -1f);
        }

        public static void CompleteLevel(int level, int gems, int deaths, float seconds)
        {
            if (level <= 0) return;
            PlayerPrefs.SetInt(Key(level, "Completado"), 1);
            if (gems > BestGems(level)) PlayerPrefs.SetInt(Key(level, "Gemas"), gems);
            int prevDeaths = BestDeaths(level);
            if (prevDeaths < 0 || deaths < prevDeaths) PlayerPrefs.SetInt(Key(level, "Muertes"), deaths);
            float prevTime = BestTime(level);
            if (prevTime < 0f || seconds < prevTime) PlayerPrefs.SetFloat(Key(level, "Tiempo"), seconds);
            PlayerPrefs.Save();
        }

        /// <summary>Último nodo seleccionado en el mapa (0 = Inicio, 1..3 = niveles).</summary>
        public static int LastMapNode
        {
            get { return PlayerPrefs.GetInt(Prefix + "Mapa.UltimoNodo", 1); }
            set { PlayerPrefs.SetInt(Prefix + "Mapa.UltimoNodo", value); }
        }

        public static float MasterVolume
        {
            get { return PlayerPrefs.GetFloat(Prefix + "Opciones.Volumen", 1f); }
            set { PlayerPrefs.SetFloat(Prefix + "Opciones.Volumen", Mathf.Clamp01(value)); }
        }

        public static void ResetAll()
        {
            for (int i = 0; i < LevelCatalog.Levels.Length; i++)
            {
                int n = LevelCatalog.Levels[i].number;
                PlayerPrefs.DeleteKey(Key(n, "Completado"));
                PlayerPrefs.DeleteKey(Key(n, "Gemas"));
                PlayerPrefs.DeleteKey(Key(n, "Muertes"));
                PlayerPrefs.DeleteKey(Key(n, "Tiempo"));
            }
            PlayerPrefs.DeleteKey(Prefix + "Mapa.UltimoNodo");
            PlayerPrefs.Save();
        }

        public static string FormatTime(float seconds)
        {
            if (seconds < 0f) return "--:--";
            int total = Mathf.FloorToInt(seconds);
            return string.Format("{0:00}:{1:00}", total / 60, total % 60);
        }
    }
}
