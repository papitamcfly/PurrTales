using UnityEngine;

namespace PurrTales
{
    /// <summary>Nombres de capas usadas por Purr-tales y utilidades de máscaras.</summary>
    public static class GameLayers
    {
        public const string Ground = "Ground";
        public const string Wall = "Wall";
        public const string PortalSurface = "PortalSurface";
        public const string Hazard = "Hazard";
        /// <summary>Plataformas de madera de un solo sentido (se pisan, pero el rayo del portal las atraviesa).</summary>
        public const string OneWay = "OneWay";
        /// <summary>Sólidos que el rayo de la pistola atraviesa (rejas, senda de prisa, velo de prisa de la Torre).</summary>
        public const string RayPass = "RayPass";

        public static readonly string[] All = { Ground, Wall, PortalSurface, Hazard, OneWay, RayPass };

        public static bool InMask(int layer, LayerMask mask)
        {
            return (mask.value & (1 << layer)) != 0;
        }

        /// <summary>Máscara por nombres (ignora los que no existan).</summary>
        public static LayerMask MaskOf(params string[] layerNames)
        {
            int mask = 0;
            for (int i = 0; i < layerNames.Length; i++)
            {
                int layer = LayerMask.NameToLayer(layerNames[i]);
                if (layer >= 0) mask |= 1 << layer;
            }
            return mask;
        }
    }
}
