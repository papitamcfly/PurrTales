using UnityEngine;

namespace PurrTales
{
    /// <summary>Superficie que desvía el rayo de la pistola (espejos arcanos de la Torre).</summary>
    public interface IPortalBeamReflector
    {
        /// <summary>Dirección de salida del rayo y punto desde donde sigue.</summary>
        bool Reflect(Vector2 inDirection, out Vector2 outDirection, out Vector2 pivot);
    }

    /// <summary>
    /// Pistola de portales: Clic izquierdo = Portal Azul, Clic derecho = Portal Naranja.
    /// Lanza un Raycast2D hacia el cursor (o stick derecho); el portal solo se abre si el primer
    /// impacto es una superficie de la capa PortalSurface, orientando la salida según hit.normal.
    /// </summary>
    [DisallowMultipleComponent]
    public class PortalGun : MonoBehaviour
    {
        [Header("Referencias")]
        public PlayerInputReader input;
        public PortalManager portalManager;
        public Camera aimCamera;
        [Tooltip("Origen del disparo. Si es nulo se usa el centro del collider del jugador.")]
        public Transform muzzle;
        public Collider2D ownerCollider;
        public PlayerDeathHandler deathHandler;

        [Header("Disparo")]
        [Tooltip("Capas que detienen el disparo (Ground, Wall, PortalSurface, Hazard).")]
        public LayerMask raycastMask;
        public float maxDistance = 40f;
        [Tooltip("Rebotes máximos del rayo en espejos arcanos.")]
        public int maxMirrorBounces = 4;

        [Header("Mira")]
        public LineRenderer aimLine;
        public Color validAimColor = new Color(1f, 1f, 1f, 0.55f);
        public Color invalidAimColor = new Color(1f, 0.3f, 0.3f, 0.25f);
        public Color blueColor = new Color(0.2f, 0.6f, 1f, 0.9f);
        public Color orangeColor = new Color(1f, 0.55f, 0.1f, 0.9f);
        [Tooltip("Duración del destello de color de la mira tras disparar.")]
        public float shotFlashTime = 0.12f;

        [Header("Desbloqueo")]
        [Tooltip("Falso = la pistola está guardada (sin mira ni disparos) hasta tomar el Cascabel Arcano.")]
        public bool unlocked = true;

        public RaycastHit2D LastAimHit { get; private set; }
        public bool AimIsValid { get; private set; }

        float flashUntil;
        Color flashColor;
        readonly System.Collections.Generic.List<Vector3> beam = new System.Collections.Generic.List<Vector3>(8);

        void Reset()
        {
            input = GetComponent<PlayerInputReader>();
            ownerCollider = GetComponent<Collider2D>();
            deathHandler = GetComponent<PlayerDeathHandler>();
            aimLine = GetComponentInChildren<LineRenderer>();
        }

        void Awake()
        {
            if (input == null) input = GetComponent<PlayerInputReader>();
            if (ownerCollider == null) ownerCollider = GetComponent<Collider2D>();
            if (deathHandler == null) deathHandler = GetComponent<PlayerDeathHandler>();
        }

        void Update()
        {
            if (aimCamera == null) aimCamera = Camera.main;
            if (portalManager == null) portalManager = PortalManager.Instance;

            bool dead = deathHandler != null && deathHandler.IsDead;
            if (input == null || dead || !unlocked)
            {
                if (aimLine != null) aimLine.enabled = false;
                return;
            }

            Vector2 origin = GetOrigin();
            Vector2 dir = input.GetAimDirection(origin, aimCamera);
            RaycastHit2D hit = CastBeam(origin, dir);
            LastAimHit = hit;
            AimIsValid = hit.collider != null && portalManager != null && portalManager.IsPortalSurface(hit.collider);

            if (input.FireBluePressed) Fire(PortalColor.Blue, hit);
            if (input.FireOrangePressed) Fire(PortalColor.Orange, hit);

            UpdateAimLine(origin, dir, hit);
        }

        /// <summary>Raycast con rebotes en espejos; deja la trayectoria en <see cref="beam"/>.</summary>
        RaycastHit2D CastBeam(Vector2 origin, Vector2 dir)
        {
            beam.Clear();
            beam.Add(origin);
            float left = maxDistance;
            Vector2 o = origin, d = dir;
            for (int bounce = 0; bounce <= maxMirrorBounces; bounce++)
            {
                RaycastHit2D h = Physics2D.Raycast(o, d, left, raycastMask);
                if (h.collider == null)
                {
                    beam.Add(o + d * left);
                    return h;
                }
                IPortalBeamReflector mirror = h.collider.GetComponent<IPortalBeamReflector>();
                Vector2 outDir, pivot;
                if (mirror == null || bounce == maxMirrorBounces || !mirror.Reflect(d, out outDir, out pivot))
                {
                    beam.Add(h.point);
                    return h;
                }
                beam.Add(pivot);
                left -= h.distance;
                d = outDir;
                o = pivot + d * 0.51f;
                if (left <= 0f) return new RaycastHit2D();
            }
            return new RaycastHit2D();
        }

        Vector2 GetOrigin()
        {
            if (muzzle != null) return muzzle.position;
            if (ownerCollider != null) return ownerCollider.bounds.center;
            return transform.position;
        }

        void Fire(PortalColor color, RaycastHit2D hit)
        {
            if (portalManager == null) return;
            bool placed = AimIsValid && portalManager.TryPlacePortal(color, hit);
            if (placed)
            {
                GameAudio.Play(color == PortalColor.Blue ? "portal_blue" : "portal_orange");
                flashColor = color == PortalColor.Blue ? blueColor : orangeColor;
                flashUntil = Time.time + shotFlashTime;
            }
            else
            {
                GameAudio.Play("portal_fail");
                flashColor = invalidAimColor;
                flashColor.a = 0.8f;
                flashUntil = Time.time + shotFlashTime * 0.5f;
            }
        }

        void UpdateAimLine(Vector2 origin, Vector2 dir, RaycastHit2D hit)
        {
            if (aimLine == null) return;
            aimLine.enabled = true;
            if (beam.Count < 2)
            {
                Vector2 end = hit.collider != null ? hit.point : origin + dir * maxDistance;
                beam.Clear();
                beam.Add(origin);
                beam.Add(end);
            }
            aimLine.positionCount = beam.Count;
            for (int i = 0; i < beam.Count; i++) aimLine.SetPosition(i, new Vector3(beam[i].x, beam[i].y, 0f));

            Color c = Time.time < flashUntil ? flashColor : (AimIsValid ? validAimColor : invalidAimColor);
            Color endColor = c;
            endColor.a *= 0.35f;
            aimLine.startColor = c;
            aimLine.endColor = endColor;
        }
    }
}
