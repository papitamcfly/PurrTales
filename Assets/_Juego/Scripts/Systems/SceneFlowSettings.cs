using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Recursos de la transición entre escenas (patita) y de la pantalla de carga.
    /// Vive en Assets/_Juego/Resources/PurrTalesSceneFlow.asset para que SceneFlow lo cargue solo.
    /// </summary>
    [CreateAssetMenu(fileName = "PurrTalesSceneFlow", menuName = "Purr-tales/Scene Flow Settings")]
    public class SceneFlowSettings : ScriptableObject
    {
        [Tooltip("Cuadros de UI_Transicion_Pata que cierran la pantalla (1-5).")]
        public Sprite[] closeFrames;
        public float[] closeDurations = { 0.04f, 0.04f, 0.04f, 0.04f, 0.12f };

        [Tooltip("Cuadros de UI_Transicion_Pata que abren la pantalla (6-10).")]
        public Sprite[] openFrames;
        public float[] openDurations = { 0.06f, 0.04f, 0.04f, 0.04f, 0.04f };

        [Tooltip("Cuadros de UI_Pantalla_Carga (se muestran si la carga tarda).")]
        public Sprite[] loadingFrames;
        public float loadingFrameDuration = 0.12f;
        [Tooltip("Segundos de carga antes de mostrar la pantalla 'Cargando'.")]
        public float showLoadingAfter = 0.25f;
        [Tooltip("Tiempo mínimo en pantalla de la animación de carga cuando aparece (evita parpadeos).")]
        public float minLoadingTime = 0.6f;
    }
}
