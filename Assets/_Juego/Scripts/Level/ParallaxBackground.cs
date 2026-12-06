using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Fondo parallax pegado a la cámara: cada capa tiene 3 copias en fila que se reciclan
    /// para cubrir cualquier distancia horizontal. factorX 0 = fija a la cámara, 1 = se mueve con el mundo.
    /// Verticalmente las capas acompañan a la cámara (las salas son muy altas).
    /// </summary>
    public class ParallaxBackground : MonoBehaviour
    {
        [System.Serializable]
        public class Layer
        {
            public Transform root;
            public float factorX = 0.2f;
            [Tooltip("Ancho de una copia en unidades de mundo (ya escalado).")]
            public float width = 24f;
        }

        public Transform cameraTransform;
        public Layer[] layers;

        Camera viewCamera;
        float baseSize = -1f;
        Vector3[] baseScales;

        void Start()
        {
            if (cameraTransform != null) viewCamera = cameraTransform.GetComponent<Camera>();
            if (viewCamera != null) baseSize = viewCamera.orthographicSize;
            if (layers != null)
            {
                baseScales = new Vector3[layers.Length];
                for (int i = 0; i < layers.Length; i++)
                    baseScales[i] = layers[i] != null && layers[i].root != null ? layers[i].root.localScale : Vector3.one;
            }
        }

        void LateUpdate()
        {
            if (cameraTransform == null || layers == null) return;
            Vector3 cam = cameraTransform.position;
            // Cuando la cámara se aleja (vista táctica) las capas crecen con ella para seguir cubriendo la pantalla.
            float k = 1f;
            if (viewCamera != null && baseSize > 0f) k = Mathf.Max(1f, viewCamera.orthographicSize / baseSize);
            for (int i = 0; i < layers.Length; i++)
            {
                Layer l = layers[i];
                if (l == null || l.root == null || l.width <= 0f) continue;
                if (baseScales != null && i < baseScales.Length) l.root.localScale = baseScales[i] * k;
                float w = l.width * k;
                // Desplazamiento de la capa respecto a la cámara, envuelto a [-w/2, w/2];
                // las copias hijas están en -w, 0 y +w, así que siempre cubren la vista.
                float off = Mathf.Repeat(-cam.x * l.factorX + w * 0.5f, w) - w * 0.5f;
                l.root.position = new Vector3(cam.x + off, cam.y, l.root.position.z);
            }
        }
    }
}
