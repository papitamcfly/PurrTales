#if UNITY_EDITOR
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace PurrTales.EditorTools
{
    /// <summary>
    /// Al abrir el proyecto (o al importar este parche) genera una sola vez el menú principal y el mapa,
    /// los pone primero en Build Settings y abre MenuPrincipal. Después deja una marca en ProjectSettings
    /// (va al repositorio) para no repetirlo; las escenas quedan como assets normales.
    /// Borra ProjectSettings/PurrTalesSetup_MenuMapa.txt para forzar que se vuelvan a generar.
    /// v2: si ya existen, se regenera una vez solo MenuPrincipal.unity para que tenga el menú de 7 botones
    /// (CONTINUAR, NUEVA PARTIDA, MAPA DE NIVELES, OPCIONES, CONTROLES, CRÉDITOS, SALIR) y las 5 opciones.
    /// </summary>
    [InitializeOnLoad]
    static class PurrTalesMenuAutoSetup
    {
        const string MarkerPath = "ProjectSettings/PurrTalesSetup_MenuMapa_v2.txt";
        const string SessionKey = "PurrTales.MenuAutoSetup.v2.Attempted";

        static PurrTalesMenuAutoSetup()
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


            // No pisar cambios sin guardar de la escena abierta.
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;

            if (File.Exists(PurrTalesMenuBuilder.MenuScenePath) && File.Exists(PurrTalesMenuBuilder.MapScenePath))
            {
                // Ya existen: solo se regenera el menú principal (el mapa queda como está).
                Debug.Log("[PurrTales] Actualizando la pantalla de inicio al menú de 7 botones...");
                if (PurrTalesMenuBuilder.BuildMainMenuOnly()) WriteMarker();
                return;
            }

            Debug.Log("[PurrTales] Generando pantalla de inicio y mapa...");
            if (PurrTalesMenuBuilder.Build()) WriteMarker();
        }

        static void WriteMarker()
        {
            File.WriteAllText(MarkerPath,
                "Purr-tales: menú principal y mapa generados.\n" +
                "Borra este archivo para que se vuelvan a generar al abrir el proyecto.\n");
        }
    }
}
#endif
