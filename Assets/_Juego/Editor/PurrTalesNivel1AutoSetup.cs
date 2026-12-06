#if UNITY_EDITOR
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;

namespace PurrTales.EditorTools
{
    /// <summary>
    /// Al importar este parche construye (o reconstruye) una sola vez la escena generada del Nivel 1 (Grutas), la agrega a Build Settings
    /// y la deja abierta para dar Play. Después deja una marca en ProjectSettings para no repetirlo.
    /// Para regenerarla: menú "Purr-tales / Construir Nivel 1 (Grutas)" (o borra la marca).
    /// </summary>
    [InitializeOnLoad]
    static class PurrTalesNivel1AutoSetup
    {
        // v2: colisiones con cajas en lugar de TilemapCollider2D. Si falta esta marca la escena se regenera una vez.
        const string MarkerPath = "ProjectSettings/PurrTalesSetup_Nivel1_v2.txt";
        const string SessionKey = "PurrTales.Nivel1AutoSetup.v2.Attempted";

        static PurrTalesNivel1AutoSetup()
        {
            if (File.Exists(MarkerPath)) return;
            EditorApplication.delayCall += TryRun;
        }

        static void TryRun()
        {
            if (File.Exists(MarkerPath) || SessionState.GetBool(SessionKey, false)) return;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode)
            {
                EditorApplication.delayCall += TryRun;
                return;
            }
            SessionState.SetBool(SessionKey, true);

            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;

            UnityEngine.Debug.Log("[PurrTales] Construyendo el Nivel 1 (Grutas)...");
            if (PurrTalesNivel1Builder.Build(false))
            {
                WriteMarker();
                EditorSceneManager.OpenScene(PurrTalesNivel1Builder.ScenePath);
            }
        }

        static void WriteMarker()
        {
            File.WriteAllText(MarkerPath,
                "Purr-tales: escena del Nivel 1 (Grutas) generada.\n" +
                "Borra este archivo (y la escena) para que se vuelva a generar al abrir el proyecto,\n" +
                "o usa el menú Purr-tales / Construir Nivel 1 (Grutas).\n");
        }
    }
}
#endif
