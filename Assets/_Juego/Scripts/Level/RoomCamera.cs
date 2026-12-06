using UnityEngine;
using UnityEngine.InputSystem;

namespace PurrTales
{
    /// <summary>
    /// Cámara por salas (estilo Celeste): sigue al gato sin salirse de la sala actual y,
    /// al cambiar de sala, se desliza a la nueva en <see cref="transitionTime"/> segundos.
    /// También hace temblores cortos (muerte, enemigos).
    /// Vista táctica: mientras se mantiene Tab (o R3 en el control) la cámara se aleja hasta mostrar
    /// la sala completa, para planear y apuntar portales a superficies fuera de pantalla.
    /// </summary>
    [RequireComponent(typeof(Camera))]
    public class RoomCamera : MonoBehaviour
    {
        public Transform target;
        public Rigidbody2D targetBody;
        public Vector2 offset = new Vector2(0f, 0.75f);
        public float followSmoothTime = 0.09f;
        public float lookAhead = 1.2f;
        public float transitionTime = 0.38f;
        [Tooltip("Redondea la cámara a la rejilla de pixeles del tileset (1/16). Puede hacer que el gato tiemble 1 px.")]
        public bool pixelSnap = false;

        [Header("Vista táctica")]
        public bool tacticalEnabled = true;
        [Tooltip("Tamaño ortográfico máximo de la vista táctica (las salas más grandes se siguen con la cámara).")]
        public float tacticalMaxSize = 16f;
        [Tooltip("Margen extra alrededor de la sala, en unidades.")]
        public float tacticalMargin = 0.6f;
        [Tooltip("Segundos para alejar / acercar.")]
        public float tacticalZoomTime = 0.16f;

        Camera cam;
        Rect room;
        bool hasRoom;
        Vector3 basePos;
        Vector3 velocity;
        float lookAheadX;
        float transitionStart = -99f;
        Vector3 transitionFrom;
        float shakeUntil;
        float shakeAmplitude;
        float baseSize;
        float sizeVelocity;
        float tacticalAmount;

        public Camera Cam { get { if (cam == null) cam = GetComponent<Camera>(); return cam; } }
        public bool InTransition { get { return Time.time - transitionStart < transitionTime; } }
        /// <summary>Tamaño ortográfico normal (sin vista táctica).</summary>
        public float BaseSize { get { return baseSize; } }
        /// <summary>0 = vista normal, 1 = vista táctica completa.</summary>
        public float TacticalAmount { get { return tacticalAmount; } }
        public bool TacticalHeld { get; private set; }
        public Rect CurrentRoomRect { get { return room; } }
        public bool HasRoom { get { return hasRoom; } }

        void Awake()
        {
            cam = GetComponent<Camera>();
            basePos = transform.position;
            baseSize = cam.orthographicSize;
        }

        /// <summary>Cambia el tamaño normal de la cámara (por ejemplo desde otro script de nivel).</summary>
        public void SetBaseSize(float size)
        {
            baseSize = Mathf.Max(1f, size);
        }

        float TacticalSize()
        {
            if (!hasRoom) return baseSize;
            float fit = Mathf.Max(room.height * 0.5f, room.width * 0.5f / Mathf.Max(0.1f, Cam.aspect)) + tacticalMargin;
            return Mathf.Clamp(fit, baseSize, Mathf.Max(baseSize, tacticalMaxSize));
        }

        static bool ReadTacticalInput()
        {
            bool held = false;
            if (Keyboard.current != null) held |= Keyboard.current.tabKey.isPressed;
            if (Gamepad.current != null) held |= Gamepad.current.rightStickButton.isPressed;
            return held;
        }

        void UpdateZoom()
        {
            TacticalHeld = tacticalEnabled && Time.timeScale > 0f && ReadTacticalInput();
            float goalSize = TacticalHeld ? TacticalSize() : baseSize;
            float size = Mathf.SmoothDamp(Cam.orthographicSize, goalSize, ref sizeVelocity, tacticalZoomTime,
                Mathf.Infinity, Time.unscaledDeltaTime);
            if (Mathf.Abs(size - goalSize) < 0.005f) { size = goalSize; sizeVelocity = 0f; }
            Cam.orthographicSize = size;
            float full = TacticalSize() - baseSize;
            tacticalAmount = full > 0.01f ? Mathf.Clamp01((size - baseSize) / full) : (TacticalHeld ? 1f : 0f);
        }

        public void SetRoom(Rect r, bool instant)
        {
            room = r;
            hasRoom = true;
            if (instant)
            {
                Snap();
                return;
            }
            transitionStart = Time.time;
            transitionFrom = basePos;
        }

        public void Snap()
        {
            basePos = Desired();
            velocity = Vector3.zero;
            transitionStart = -99f;
            transform.position = basePos;
        }

        public void Shake(float amplitude, float duration)
        {
            shakeAmplitude = Mathf.Max(shakeAmplitude * (Time.time < shakeUntil ? 1f : 0f), amplitude);
            shakeUntil = Mathf.Max(shakeUntil, Time.time + duration);
        }

        Vector3 Desired()
        {
            Vector3 p = basePos;
            if (target != null)
            {
                p.x = target.position.x + offset.x + lookAheadX;
                p.y = target.position.y + offset.y;
            }
            if (hasRoom)
            {
                float halfH = Cam.orthographicSize;
                float halfW = halfH * Cam.aspect;
                p.x = room.width <= halfW * 2f ? room.center.x : Mathf.Clamp(p.x, room.xMin + halfW, room.xMax - halfW);
                p.y = room.height <= halfH * 2f ? room.center.y : Mathf.Clamp(p.y, room.yMin + halfH, room.yMax - halfH);
            }
            p.z = transform.position.z;
            return p;
        }

        void LateUpdate()
        {
            UpdateZoom();
            if (targetBody != null)
            {
                float desiredAhead = Mathf.Clamp(targetBody.linearVelocity.x * 0.12f, -lookAhead, lookAhead);
                lookAheadX = Mathf.Lerp(lookAheadX, desiredAhead, Time.deltaTime * 3f);
            }

            Vector3 goal = Desired();
            float t = (Time.time - transitionStart) / Mathf.Max(0.01f, transitionTime);
            if (t < 1f)
            {
                float e = t * t * (3f - 2f * t);
                basePos = Vector3.Lerp(transitionFrom, goal, e);
                velocity = Vector3.zero;
            }
            else
            {
                basePos = Vector3.SmoothDamp(basePos, goal, ref velocity, followSmoothTime);
            }

            Vector3 shake = Vector3.zero;
            if (Time.time < shakeUntil)
            {
                float k = (shakeUntil - Time.time);
                shake = (Vector3)(Random.insideUnitCircle * shakeAmplitude * Mathf.Clamp01(k * 8f));
            }
            Vector3 final = basePos + shake;
            if (pixelSnap)
            {
                final.x = Mathf.Round(final.x * 16f) / 16f;
                final.y = Mathf.Round(final.y * 16f) / 16f;
            }
            transform.position = final;
        }
    }
}
