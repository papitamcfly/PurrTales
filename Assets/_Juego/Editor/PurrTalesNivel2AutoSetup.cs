#if UNITY_EDITOR
using System;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace PurrTales.EditorTools
{
    /// <summary>
    /// Construye una sola vez la escena del Nivel 2 (Torre) al abrir el proyecto: importa y recorta el arte de la Torre,
    /// genera Scenes/Nivel2_Torre.unity desde Levels/Nivel2/Nivel2_Salas.json, la agrega a Build Settings y la deja
    /// abierta para dar Play. Espera a que terminen las integraciones del Nivel 1 (comparten la escena base).
    /// Deja el resultado en Logs/PurrTales_Integracion_Nivel2.txt.
    /// v5: senda de prisa y escarcha detectan al gato por su cuenta; la senda no frena salvo al presionar al lado contrario.
    /// v6: revisión de jugabilidad sala por sala (14, 30, 31, 36, 38, 39, 40, 41, AB, EB rediseñadas para que cada pieza
    ///     sea necesaria), engrane que sí empuja hacia arriba y menú de pausa.
    /// v7: el aplastador pegado a una pared ya cae (el cast lo daba por apoyado en la pared).
    /// v9: sala 32 con enredaderas en toda la cara izquierda de cada almena (se trepa; el wall bounce queda como atajo).
    /// v8: sala 32 nueva (Las Almenas: tres muros que solo se pasan con wall bounce, toda la sala en pantalla).
    /// v4: piezas limitadas a su sala (la niebla mataba en todo el nivel) y aplastamiento solo con sólidos móviles.
    /// v3: cada pieza en su propio archivo (Unity no guardaba en la escena las que compartían archivo) y runa propia.
    /// v2: sala 05 rediseñada (ráfaga obligatoria, riel a salida alta) y runas con impulso sostenido.
    /// Para repetirlo: borra ProjectSettings/PurrTalesSetup_Nivel2_v9.txt o usa "Purr-tales / Construir Nivel 2 (Torre)".
    /// </summary>
    [InitializeOnLoad]
    static class PurrTalesNivel2AutoSetup
    {
        const string MarkerPath = "ProjectSettings/PurrTalesSetup_Nivel2_v9.txt";
        const string ReportPath = "Logs/PurrTales_Integracion_Nivel2.txt";
        const string SessionKey = "PurrTales.Nivel2.v9.Attempted";

        // Integraciones del Nivel 1 que deben ir antes (marca en disco o ya intentadas en esta sesión).
        static readonly string[,] Before =
        {
            { "ProjectSettings/PurrTalesSetup_Nivel1_v3.txt", "PurrTales.Nivel1AutoSetup.v2.Attempted" },
            { "ProjectSettings/PurrTalesSetup_Nivel1_Peligros_v4.txt", "PurrTales.Nivel1Peligros.v4.Attempted" },
        };

        static readonly StringBuilder log = new StringBuilder();
        static int waits;

        static PurrTalesNivel2AutoSetup()
        {
            if (File.Exists(MarkerPath)) return;
            EditorApplication.delayCall += TryRun;
        }

        static bool PreviousDone()
        {
            for (int i = 0; i < Before.GetLength(0); i++)
                if (!File.Exists(Before[i, 0]) && !SessionState.GetBool(Before[i, 1], false)) return false;
            return true;
        }

        static void TryRun()
        {
            if (File.Exists(MarkerPath) || SessionState.GetBool(SessionKey, false)) return;
            bool busy = EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode;
            // Espera a las integraciones del Nivel 1 (hasta ~600 vueltas del editor; después sigue de todos modos).
            if (busy || (!PreviousDone() && waits++ < 600))
            {
                EditorApplication.delayCall += TryRun;
                return;
            }
            SessionState.SetBool(SessionKey, true);
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;

            log.Length = 0;
            log.AppendLine("Purr-tales · integración del Nivel 2 (Torre)");
            log.AppendLine("Fecha: " + DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss"));
            Application.logMessageReceived += Capture;
            bool ok = false;
            try
            {
                AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
                ok = PurrTalesNivel2Builder.Build(false);
                log.AppendLine(ok ? "RESULTADO: OK" : "RESULTADO: Build devolvió false");
            }
            catch (Exception e)
            {
                log.AppendLine("RESULTADO: EXCEPCIÓN\n" + e);
            }
            finally
            {
                Application.logMessageReceived -= Capture;
                Directory.CreateDirectory("Logs");
                File.WriteAllText(ReportPath, log.ToString());
            }
            if (ok)
            {
                File.WriteAllText(MarkerPath, "Nivel 2 (Torre) integrado. Borra este archivo para volver a construirlo.\n");
                EditorSceneManager.OpenScene(PurrTalesNivel2Builder.ScenePath);
            }
        }

        static void Capture(string message, string stackTrace, LogType type)
        {
            if (type == LogType.Log) { log.AppendLine("[Log] " + message); return; }
            log.AppendLine("[" + type + "] " + message);
            if (type != LogType.Warning) log.AppendLine(stackTrace);
        }
    }
}
#endif
