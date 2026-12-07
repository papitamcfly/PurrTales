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
    /// Construye una sola vez la escena del Nivel 3 (La Fortaleza) al abrir el proyecto si aún no existe
    /// o si falta el marcador ProjectSettings/PurrTalesSetup_Nivel3_v2.txt.
    /// Deja el resultado en Logs/PurrTales_Integracion_Nivel3.txt.
    /// Para repetirlo: borra ProjectSettings/PurrTalesSetup_Nivel3_v2.txt o usa "Purr-tales / Construir Nivel 3 (Fortaleza)".
    /// </summary>
    [InitializeOnLoad]
    static class PurrTalesNivel3AutoSetup
    {
        const string MarkerPath = "ProjectSettings/PurrTalesSetup_Nivel3_v2.txt";
        const string ReportPath = "Logs/PurrTales_Integracion_Nivel3.txt";
        const string SessionKey = "PurrTales.Nivel3.v2.Attempted";

        static readonly StringBuilder log = new StringBuilder();

        static PurrTalesNivel3AutoSetup()
        {
            if (Application.isBatchMode) return;
            EditorApplication.delayCall += RepairSheets;
            if (File.Exists(MarkerPath) && File.Exists(PurrTalesNivel3Builder.ScenePath)) return;
            EditorApplication.delayCall += TryRun;
        }

        /// <summary>
        /// Revisa en cada carga que las hojas del jefe (forma verdadera) y del final (Hechicero) estén recortadas
        /// en cuadrícula a 16 px por unidad y sin filtro. Si Unity las importó con su configuración por defecto,
        /// las vuelve a recortar; los cuadros conservan sus nombres (_0, _1...), así que la escena no se reconstruye.
        /// </summary>
        static void RepairSheets()
        {
            if (Application.isBatchMode) return;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode)
            {
                if (!EditorApplication.isPlayingOrWillChangePlaymode) EditorApplication.delayCall += RepairSheets;
                return;
            }
            try { PurrTalesNivel3Builder.ConfigureArt(); }
            catch (Exception e) { Debug.LogWarning("[PurrTales] No se pudieron revisar las hojas del Nivel 3: " + e.Message); }
        }

        static void TryRun()
        {
            if (Application.isBatchMode) return;
            if ((File.Exists(MarkerPath) && File.Exists(PurrTalesNivel3Builder.ScenePath)) || SessionState.GetBool(SessionKey, false))
                return;

            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode)
            {
                EditorApplication.delayCall += TryRun;
                return;
            }

            SessionState.SetBool(SessionKey, true);
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;

            log.Length = 0;
            log.AppendLine("Purr-tales · integración del Nivel 3 (La Fortaleza)");
            log.AppendLine("Fecha: " + DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss"));
            Application.logMessageReceived += Capture;
            bool ok = false;
            try
            {
                AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
                ok = PurrTalesNivel3Builder.Build(false);
                if (ok) ok = PurrTalesNivel3Builder.AuditBuiltScene();
                log.AppendLine(ok ? "RESULTADO: OK" : "RESULTADO: Build o Auditoría devolvió false");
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
                File.WriteAllText(MarkerPath, "Nivel 3 (La Fortaleza) integrado. Borra este archivo para volver a construirlo.\n");
                EditorSceneManager.OpenScene(PurrTalesNivel3Builder.ScenePath);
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
