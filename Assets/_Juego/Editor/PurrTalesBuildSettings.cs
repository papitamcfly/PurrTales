#if UNITY_EDITOR
using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEngine;

namespace PurrTales.EditorTools
{
    /// <summary>
    /// Deja listo el proyecto para compilar el .exe final, una sola vez al abrir Unity (y desde el menú
    /// "Purr-tales / Aplicar configuración del .exe"):
    ///  - Compañía: "UTT - Equipo Purr-tales" y producto "Purr-tales".
    ///  - Ventana redimensionable (para cuando en Opciones se elige PANTALLA: VENTANA).
    ///  - Ícono del .exe: Assets/_Juego/Art/Purr-tales/UI/Icono_PurrTales.png (pixel art, sin filtro ni compresión).
    /// Deja la marca ProjectSettings/PurrTalesSetup_Exe_v1.txt; bórrala para repetirlo.
    /// </summary>
    [InitializeOnLoad]
    static class PurrTalesBuildSettings
    {
        const string MarkerPath = "ProjectSettings/PurrTalesSetup_Exe_v1.txt";
        const string SessionKey = "PurrTales.Exe.v1.Attempted";
        public const string IconPath = "Assets/_Juego/Art/Purr-tales/UI/Icono_PurrTales.png";
        public const string Company = "UTT - Equipo Purr-tales";
        public const string Product = "Purr-tales";

        static PurrTalesBuildSettings()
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
            if (Apply())
                File.WriteAllText(MarkerPath, "Purr-tales: compañía, ventana redimensionable e ícono del .exe aplicados.\nBorra este archivo para repetirlo.\n");
        }

        [MenuItem("Purr-tales/Aplicar configuración del .exe", false, 40)]
        public static void ApplyFromMenu()
        {
            if (Apply()) Debug.Log("[PurrTales] Configuración del .exe aplicada (compañía, ventana redimensionable e ícono).");
        }

        public static bool Apply()
        {
            PlayerSettings.companyName = Company;
            PlayerSettings.productName = Product;
            PlayerSettings.resizableWindow = true;

            if (!File.Exists(IconPath))
            {
                Debug.LogWarning("[PurrTales] Falta el ícono " + IconPath + ": el .exe quedaría con el ícono de Unity.");
                return false;
            }
            var ti = AssetImporter.GetAtPath(IconPath) as TextureImporter;
            if (ti != null)
            {
                bool dirty = false;
                if (ti.textureType != TextureImporterType.Default) { ti.textureType = TextureImporterType.Default; dirty = true; }
                if (ti.filterMode != FilterMode.Point) { ti.filterMode = FilterMode.Point; dirty = true; }
                if (ti.textureCompression != TextureImporterCompression.Uncompressed) { ti.textureCompression = TextureImporterCompression.Uncompressed; dirty = true; }
                if (ti.mipmapEnabled) { ti.mipmapEnabled = false; dirty = true; }
                if (ti.npotScale != TextureImporterNPOTScale.None) { ti.npotScale = TextureImporterNPOTScale.None; dirty = true; }
                if (!ti.alphaIsTransparency) { ti.alphaIsTransparency = true; dirty = true; }
                if (dirty) ti.SaveAndReimport();
            }
            var icon = AssetDatabase.LoadAssetAtPath<Texture2D>(IconPath);
            if (icon == null)
            {
                Debug.LogWarning("[PurrTales] No se pudo cargar el ícono " + IconPath);
                return false;
            }
            // Ícono por defecto (lo usan todas las plataformas, incluido el .exe de Windows).
            PlayerSettings.SetIcons(NamedBuildTarget.Unknown, new[] { icon }, IconKind.Any);
            AssetDatabase.SaveAssets();
            return true;
        }
    }
}
#endif
