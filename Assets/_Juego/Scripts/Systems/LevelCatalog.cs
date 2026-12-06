using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Catálogo central de escenas y niveles de Purr-tales.
    /// Para agregar un nivel nuevo: crea su escena, agrégala a Build Settings y registra aquí su nombre.
    /// </summary>
    public static class LevelCatalog
    {
        public const string MainMenuScene = "MenuPrincipal";
        public const string MapScene = "Mapa";

        public struct LevelInfo
        {
            public int number;
            public string title;          // "NIVEL 1"
            public string name;           // "GRUTAS"
            public string scene;          // escena definitiva del nivel
            public string fallbackScene;  // escena temporal mientras la definitiva no exista
            public int totalGems;

            public LevelInfo(int number, string title, string name, string scene, string fallbackScene, int totalGems)
            {
                this.number = number;
                this.title = title;
                this.name = name;
                this.scene = scene;
                this.fallbackScene = fallbackScene;
                this.totalGems = totalGems;
            }
        }

        public static readonly LevelInfo[] Levels =
        {
            // Mientras Nivel1_Grutas no exista, el mapa abre la escena de prueba.
            new LevelInfo(1, "NIVEL 1", "GRUTAS", "Nivel1_Grutas", "PurrTales_Prueba", 10),
            new LevelInfo(2, "NIVEL 2", "TORRE", "Nivel2_Torre", null, 10),
            new LevelInfo(3, "NIVEL 3", "FORTALEZA", "Nivel3_Fortaleza", null, 10),
        };

        public static int LevelCount { get { return Levels.Length; } }

        public static bool TryGet(int number, out LevelInfo info)
        {
            for (int i = 0; i < Levels.Length; i++)
            {
                if (Levels[i].number == number)
                {
                    info = Levels[i];
                    return true;
                }
            }
            info = default(LevelInfo);
            return false;
        }

        /// <summary>True si la escena está en Build Settings y se puede cargar.</summary>
        public static bool CanLoad(string sceneName)
        {
            return !string.IsNullOrEmpty(sceneName) && Application.CanStreamedLevelBeLoaded(sceneName);
        }

        /// <summary>Escena que se debe cargar para el nivel (definitiva o temporal). Null si ninguna existe.</summary>
        public static string ResolveScene(int number)
        {
            LevelInfo info;
            if (!TryGet(number, out info)) return null;
            if (CanLoad(info.scene)) return info.scene;
            if (CanLoad(info.fallbackScene)) return info.fallbackScene;
            return null;
        }

        /// <summary>Número de nivel al que pertenece una escena (0 si no es un nivel).</summary>
        public static int LevelForScene(string sceneName)
        {
            if (string.IsNullOrEmpty(sceneName)) return 0;
            for (int i = 0; i < Levels.Length; i++)
            {
                if (Levels[i].scene == sceneName || Levels[i].fallbackScene == sceneName) return Levels[i].number;
            }
            return 0;
        }
    }
}
