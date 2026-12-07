using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Sólido móvil de la Torre (riel, engrane, aplastador, contrapeso, bloque de eco).
    /// Cuerpo cinemático que lleva al gato parado encima, le pasa su velocidad al saltar y puede llevar
    /// superficie clara en algunas caras (el portal se mueve con él y su velocidad empuja al salir).
    /// La posición se maneja como esquina inferior izquierda, igual que en el simulador.
    /// </summary>
    [DefaultExecutionOrder(-100)]
    public abstract class TowerMover : TowerPiece, IPortalSurfaceFilter, IPortalHostVelocity
    {
        public Vector2 size = new Vector2(3f, 1f);
        [Header("Caras con superficie clara")]
        public bool portalUp, portalDown, portalLeft, portalRight;
        public Rigidbody2D body;
        public SpriteRenderer[] pulseRenderers;

        public Vector2 Velocity { get; protected set; }
        public Vector2 HostVelocity { get { return Velocity; } }
        public Vector2 HostCenter { get { return pos + size * 0.5f; } }
        public bool Riding { get; private set; }
        /// <summary>Esquina inferior izquierda actual.</summary>
        public Vector2 Pos { get { return pos; } }

        protected Vector2 pos;
        protected Vector2 start;
        bool started;

        protected virtual void Awake()
        {
            body = HazardUtil.EnsureKinematic(gameObject);
            body.interpolation = RigidbodyInterpolation2D.Interpolate;
            start = (Vector2)transform.position - size * 0.5f;
            pos = start;
        }

        protected override void OnRestart()
        {
            ResetMover();
            pos = Initial();
            Velocity = Vector2.zero;
            Place(pos, true);
        }

        protected virtual void ResetMover() { }
        protected virtual Vector2 Initial() { return start; }

        public bool AcceptsPortal(Vector2 n)
        {
            if (n.y > 0.7f) return portalUp;
            if (n.y < -0.7f) return portalDown;
            if (n.x > 0.7f) return portalRight;
            if (n.x < -0.7f) return portalLeft;
            return false;
        }

        /// <summary>El gato está parado sobre la cara de arriba.</summary>
        public bool IsPlayerRiding()
        {
            TowerPlayer p = TowerPlayer.Instance;
            Bounds b;
            if (p == null || !p.Alive || !p.TryBounds(out b)) return false;
            if (p.dash != null && p.dash.IsDashing) return false;
            if (p.movement.IsCaptured) return false;
            if (p.body.linearVelocity.y > 0.5f + Mathf.Max(0f, Velocity.y)) return false;
            float top = pos.y + size.y;
            if (b.min.y < top - 0.08f || b.min.y > top + 0.14f) return false;
            return b.max.x > pos.x + 0.02f && b.min.x < pos.x + size.x - 0.02f;
        }

        protected abstract Vector2 Step(float t, bool riding, float dt);

        protected virtual void FixedUpdate()
        {
            if (!started) { started = true; ResetMover(); pos = Initial(); Place(pos, true); }
            float dt = Time.fixedDeltaTime;
            Riding = IsPlayerRiding();
            Vector2 next = Step(T, Riding, dt);
            Vector2 delta = next - pos;
            Velocity = delta / dt;
            pos = next;
            Place(pos, false);

            TowerPlayer p = TowerPlayer.Instance;
            if (Riding && p != null)
            {
                // Horizontal: se lleva al gato con la plataforma (sin fricción no lo arrastraría la física).
                if (Mathf.Abs(delta.x) > 0f) p.body.position += new Vector2(delta.x, 0f);
                // Vertical: el gato se mueve con la velocidad de la plataforma (la física lo deja pegado a ella).
                Vector2 v = p.body.linearVelocity;
                v.y = Velocity.y;
                p.body.linearVelocity = v;
                p.movement.SetPlatformVelocity(Velocity);
            }
        }

        void Place(Vector2 bottomLeft, bool snap)
        {
            Vector2 c = bottomLeft + size * 0.5f;
            if (snap)
            {
                body.position = c;
                transform.position = new Vector3(c.x, c.y, transform.position.z);
            }
            else body.MovePosition(c);
        }

        protected virtual void Update()
        {
            if (pulseRenderers == null) return;
            bool moving = Velocity.sqrMagnitude > 0.05f;
            for (int i = 0; i < pulseRenderers.Length; i++)
                if (pulseRenderers[i] != null) pulseRenderers[i].enabled = moving;
        }
    }
}
