using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Progreso guardado en PlayerPrefs: niveles completados (desbloquean el siguiente), mejores marcas y la partida
    /// en curso (nivel y sala donde se quedó) para CONTINUAR.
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

        /// <summary>El nivel 1 siempre está disponible; los demás se desbloquean al completar el anterior
        /// (o todos con el MODO DEMO).</summary>
        public static bool IsUnlocked(int level)
        {
            return level <= 1 || DemoMode || IsCompleted(level - 1);
        }

        /// <summary>
        /// MODO DEMO para presentar el juego: desbloquea los 3 niveles en el mapa y deja "IR A SALA" en la pausa
        /// también en el .exe final. Se prende y apaga con F9 en el menú principal (o mantener Select + Start en el control).
        /// </summary>
        public static bool DemoMode
        {
            get { return PlayerPrefs.GetInt(Prefix + "Demo", 0) == 1; }
            set { PlayerPrefs.SetInt(Prefix + "Demo", value ? 1 : 0); PlayerPrefs.Save(); }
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
            SaveAtMap();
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

        /// <summary>Volumen de la música elegido por el jugador (0..1), aparte del general.</summary>
        public static float MusicVolume
        {
            get { return PlayerPrefs.GetFloat(Prefix + "Opciones.Musica", 1f); }
            set { PlayerPrefs.SetFloat(Prefix + "Opciones.Musica", Mathf.Clamp01(value)); }
        }

        /// <summary>Volumen de los efectos elegido por el jugador (0..1), aparte del general.</summary>
        public static float SfxVolume
        {
            get { return PlayerPrefs.GetFloat(Prefix + "Opciones.Efectos", 1f); }
            set { PlayerPrefs.SetFloat(Prefix + "Opciones.Efectos", Mathf.Clamp01(value)); }
        }

        // ------------------------------------------------------------------ partida (Continuar / Nueva partida)

        /// <summary>True si hay una partida que continuar (se jugó al menos una sala o se completó un nivel).</summary>
        public static bool HasSave
        {
            get { return PlayerPrefs.GetInt(Prefix + "Partida.Existe", 0) == 1 || IsCompleted(1); }
        }

        /// <summary>Nivel donde se quedó (0 = en el mapa, entre niveles).</summary>
        public static int SavedLevel { get { return PlayerPrefs.GetInt(Prefix + "Partida.Nivel", 0); } }

        /// <summary>Sala donde se quedó dentro de <see cref="SavedLevel"/> ("" = inicio del nivel).</summary>
        public static string SavedRoom { get { return PlayerPrefs.GetString(Prefix + "Partida.Sala", ""); } }

        /// <summary>True si ya se vio el final del juego (el gato se convirtió en hechicero).</summary>
        public static bool GameCompleted
        {
            get { return PlayerPrefs.GetInt(Prefix + "Partida.Final", 0) == 1; }
            set { PlayerPrefs.SetInt(Prefix + "Partida.Final", value ? 1 : 0); PlayerPrefs.Save(); }
        }

        /// <summary>Guarda la sala actual (lo llama LevelDirector al entrar a cada sala).</summary>
        public static void SaveRoom(int level, string roomId)
        {
            if (level <= 0) return;
            if (SavedLevel == level && SavedRoom == roomId && PlayerPrefs.GetInt(Prefix + "Partida.Existe", 0) == 1) return;
            PlayerPrefs.SetInt(Prefix + "Partida.Existe", 1);
            PlayerPrefs.SetInt(Prefix + "Partida.Nivel", level);
            PlayerPrefs.SetString(Prefix + "Partida.Sala", roomId ?? "");
            PlayerPrefs.Save();
        }

        /// <summary>Al completar un nivel la partida sigue desde el mapa.</summary>
        public static void SaveAtMap()
        {
            PlayerPrefs.SetInt(Prefix + "Partida.Existe", 1);
            PlayerPrefs.SetInt(Prefix + "Partida.Nivel", 0);
            PlayerPrefs.SetString(Prefix + "Partida.Sala", "");
            PlayerPrefs.Save();
        }

        static int pendingLevel;
        static string pendingRoom;

        /// <summary>CONTINUAR: el siguiente nivel que se cargue empieza en esta sala.</summary>
        public static void SetPendingRoom(int level, string roomId)
        {
            pendingLevel = level;
            pendingRoom = roomId;
        }

        /// <summary>LevelDirector toma la sala pendiente (una sola vez) si es de su nivel.</summary>
        public static bool TakePendingRoom(int level, out string roomId)
        {
            roomId = null;
            if (pendingLevel != level || string.IsNullOrEmpty(pendingRoom)) return false;
            roomId = pendingRoom;
            pendingLevel = 0;
            pendingRoom = null;
            return true;
        }

        /// <summary>NUEVA PARTIDA: borra el avance (niveles, marcas, sala guardada y final) y conserva las opciones.</summary>
        public static void NewGame()
        {
            ResetAll();
            PlayerPrefs.DeleteKey(Prefix + "Partida.Existe");
            PlayerPrefs.DeleteKey(Prefix + "Partida.Nivel");
            PlayerPrefs.DeleteKey(Prefix + "Partida.Sala");
            PlayerPrefs.DeleteKey(Prefix + "Partida.Final");
            PlayerPrefs.DeleteKey(Prefix + "Demo");
            pendingLevel = 0;
            pendingRoom = null;
            PlayerPrefs.Save();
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
