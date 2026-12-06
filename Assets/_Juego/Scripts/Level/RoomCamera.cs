using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Cámara por salas (estilo Celeste): sigue al gato sin salirse de la sala actual y,
    /// al cambiar de sala, se desliza a la nueva en <see cref="transitionTime"/> segundos.
    /// También hace temblores cortos (muerte, enemigos).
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

        public Camera Cam { get { if (cam == null) cam = GetComponent<Camera>(); return cam; } }
        public bool InTransition { get { return Time.time - transitionStart < transitionTime; } }

        void Awake()
        {
            cam = GetComponent<Camera>();
            basePos = transform.position;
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
