using UnityEngine;
using UnityEngine.Events;

namespace PurrTales
{
    /// <summary>
    /// Cristal de rebote: al tocarlo lanza al jugador en su dirección (8 direcciones, arriba por defecto) con una
    /// velocidad fija y RECARGA el dash. Sin daño, con un breve enfriamiento.
    /// Cuadros (N1_Cristal_Rebote, dibujado apuntando ARRIBA): 0-3 pulso en reposo, 4-7 rebote (aplasta, destello, suelta).
    /// </summary>
    [RequireComponent(typeof(Collider2D))]
    public class BounceCrystal : MonoBehaviour, ILevelResettable
    {
        public enum BounceDirection { Up, UpRight, Right, DownRight, Down, DownLeft, Left, UpLeft }

        public BounceDirection direction = BounceDirection.Up;
        [Tooltip("Velocidad de lanzamiento en unidades por segundo.")]
        public float launchSpeed = 17f;
        public float cooldown = 0.25f;
        [Tooltip("Segundos que se bloquea el control horizontal tras un lanzamiento con componente horizontal.")]
        public float horizontalLock = 0.2f;
        public SpriteRenderer spriteRenderer;
        public Sprite[] idleFrames;
        public Sprite[] bounceFrames;
        public float idleFrameDuration = 0.14f;
        public float bounceFrameDuration = 0.05f;
        public UnityEvent onBounce;

        Collider2D col;
        float readyAt;
        float bounceStart = -99f;
        float animOffset;

        /// <summary>Dirección de lanzamiento normalizada.</summary>
        public Vector2 LaunchVector
        {
            get
            {
                switch (direction)
                {
                    case BounceDirection.Up: return Vector2.up;
                    case BounceDirection.UpRight: return new Vector2(1f, 1f).normalized;
                    case BounceDirection.Right: return Vector2.right;
                    case BounceDirection.DownRight: return new Vector2(1f, -1f).normalized;
                    case BounceDirection.Down: return Vector2.down;
                    case BounceDirection.DownLeft: return new Vector2(-1f, -1f).normalized;
                    case BounceDirection.Left: return Vector2.left;
                    default: return new Vector2(-1f, 1f).normalized;
                }
            }
        }

        void Awake()
        {
            col = GetComponent<Collider2D>();
            col.isTrigger = true;
            animOffset = Random.value * 4f;
            ApplyRotation();
            HazardRegistry.Register(this, "bounce", "CRISTAL DE REBOTE", "TE LANZA Y RECUPERAS EL DASH - SIN DAÑO");
        }

        void OnEnable() { LevelSession.Register(this); }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            HazardRegistry.Unregister(this);
        }

        void ApplyRotation()
        {
            if (spriteRenderer == null) return;
            Vector2 v = LaunchVector;
            float angle = Mathf.Atan2(v.y, v.x) * Mathf.Rad2Deg - 90f;   // el arte apunta arriba
            spriteRenderer.transform.localRotation = Quaternion.Euler(0f, 0f, angle);
        }

        void Update()
        {
            if (spriteRenderer == null) return;
            float since = Time.time - bounceStart;
            Sprite s;
            if (since >= 0f && HazardUtil.Once(bounceFrames, since, bounceFrameDuration, out s))
            {
                spriteRenderer.sprite = s;
                return;
            }
            s = HazardUtil.Loop(idleFrames, Time.time + animOffset, idleFrameDuration);
            if (s != null) spriteRenderer.sprite = s;
        }

        void OnTriggerEnter2D(Collider2D other) { Touch(other); }
        void OnTriggerStay2D(Collider2D other) { Touch(other); }

        void Touch(Collider2D other)
        {
            if (Time.time < readyAt) return;
            PlayerDeathHandler player = HazardUtil.FromCollider(other);
            if (player == null || player.rb == null) return;
            readyAt = Time.time + cooldown;
            bounceStart = Time.time;

            Vector2 dir = LaunchVector;
            Vector2 v = player.rb.linearVelocity;
            if (player.dash != null)
            {
                player.dash.CancelDash();
                player.dash.RechargeDash(true);
            }
            if (Mathf.Abs(dir.x) > 0.01f) v.x = dir.x * launchSpeed;
            if (Mathf.Abs(dir.y) > 0.01f) v.y = dir.y * launchSpeed;
            else v.y = Mathf.Max(v.y, 3.5f);                       // lanzamiento horizontal: pequeño impulso para despegar
            player.rb.linearVelocity = v;
            if (player.movement != null)
            {
                player.movement.IsJumpRising = false;
                if (Mathf.Abs(dir.x) > 0.01f) player.movement.LockHorizontalControl(horizontalLock);
            }
            HazardUtil.Shake(0.05f, 0.08f);
            if (onBounce != null) onBounce.Invoke();
            GameAudio.PlayAt("crystal_bounce", transform.position);
        }

        public void ResetForRespawn()
        {
            readyAt = 0f;
            bounceStart = -99f;
        }
    }
}
