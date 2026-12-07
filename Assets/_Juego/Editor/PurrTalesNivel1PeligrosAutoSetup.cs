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
    /// Integra una sola vez los peligros y enemigos nuevos del Nivel 1: configura y corta los sprites de
    /// Art/Purr-tales/Nivel1_Grutas/Nuevos y reconstruye la escena Nivel1_Grutas con los objetos del JSON.
    /// Deja el resultado (y cualquier error) en Logs/PurrTales_Integracion_Nivel1.txt.
    /// Para repetirlo: borra ProjectSettings/PurrTalesSetup_Nivel1_Peligros_v5.txt o usa el menú
    /// "Purr-tales / Construir Nivel 1 (Grutas)".
    /// v4: farol de entrada en la sala 16, pisotón de la baba y marea de ácido translúcida.
    /// </summary>
    [InitializeOnLoad]
    static class PurrTalesNivel1PeligrosAutoSetup
    {
        const string MarkerPath = "ProjectSettings/PurrTalesSetup_Nivel1_Peligros_v5.txt";
        const string ReportPath = "Logs/PurrTales_Integracion_Nivel1.txt";
        const string SessionKey = "PurrTales.Nivel1Peligros.v5.Attempted";

        static readonly StringBuilder log = new StringBuilder();

        static PurrTalesNivel1PeligrosAutoSetup()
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

            log.Length = 0;
            log.AppendLine("Purr-tales · integración de peligros y enemigos del Nivel 1");
            log.AppendLine("Fecha: " + DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss"));
            Application.logMessageReceived += Capture;
            bool ok = false;
            try
            {
                AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
                ok = PurrTalesNivel1Builder.Build(false);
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
                File.WriteAllText(MarkerPath, "Peligros y enemigos del Nivel 1 integrados. Borra este archivo para repetirlo.\n");
                EditorSceneManager.OpenScene(PurrTalesNivel1Builder.ScenePath);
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
