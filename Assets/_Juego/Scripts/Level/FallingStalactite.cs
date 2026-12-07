using UnityEngine;
using UnityEngine.Events;

namespace PurrTales
{
    /// <summary>
    /// Estalactita que cuelga del techo. Cuando el jugador pasa debajo (dentro de <see cref="triggerHalfWidth"/> y con
    /// línea libre) tiembla <see cref="shakeTime"/> s y cae con gravedad: mata al contacto y se rompe contra el suelo.
    /// Se restaura al reaparecer el jugador. El objeto vive en el punto de anclaje del techo (arriba al centro).
    /// Cuadros (N1_Estalactita, 16x32): 0 reposo, 1-2 temblor, 3 cayendo, 4-7 rotura.
    /// </summary>
    public class FallingStalactite : MonoBehaviour, ILevelResettable
    {
        public enum StalactiteState { Hanging, Shaking, Falling, Shattering, Gone }

        public SpriteRenderer spriteRenderer;
        public Sprite[] frames;
        [Tooltip("Largo de la estalactita en unidades (2 = sprite de 16x32).")]
        public float length = 2f;
        [Header("Disparo")]
        [Tooltip("Mitad del ancho de la zona de disparo bajo la estalactita.")]
        public float triggerHalfWidth = 1.1f;
        [Tooltip("Distancia máxima hacia abajo a la que reacciona.")]
        public float triggerRange = 12f;
        public float shakeTime = 0.4f;
        public float shakeAmount = 0.05f;
        [Header("Caída")]
        public float gravity = 38f;
        public float maxFallSpeed = 22f;
        [Tooltip("Mitad del ancho del hitbox letal.")]
        public float hitHalfWidth = 0.28f;
        public float shatterFrameTime = 0.07f;
        [Tooltip("Zona de la sala que activa la estalactita (vacía = siempre).")]
        public Rect activeRect;

        public UnityEvent onShake;
        public UnityEvent onFall;
        public UnityEvent onShatter;

        public StalactiteState State { get { return state; } }

        StalactiteState state = StalactiteState.Hanging;
        Vector3 home;
        Vector3 spriteHome;
        float stateTime;
        float fallSpeed;

        void Awake()
        {
            home = transform.position;
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
            if (spriteRenderer != null) spriteHome = spriteRenderer.transform.localPosition;
            HazardRegistry.Register(this, "stalactite", "ESTALACTITA", "TIEMBLA ANTES DE CAER - NO TE QUEDES DEBAJO");
        }

        void OnEnable() { LevelSession.Register(this); }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            HazardRegistry.Unregister(this);
        }

        Vector2 Tip { get { return new Vector2(transform.position.x, transform.position.y - length); } }

        void Update()
        {
            stateTime += Time.deltaTime;
            switch (state)
            {
                case StalactiteState.Hanging:
                    if (PlayerBelow()) Enter(StalactiteState.Shaking);
                    break;
                case StalactiteState.Shaking:
                {
                    if (spriteRenderer != null)
                    {
                        float u = stateTime / Mathf.Max(0.01f, shakeTime);
                        int f = (Mathf.FloorToInt(stateTime * 24f) % 2) == 0 ? 1 : 2;
                        if (frames != null && frames.Length > 0) spriteRenderer.sprite = frames[Mathf.Min(f, frames.Length - 1)];
                        float amp = shakeAmount * (0.5f + u);
                        spriteRenderer.transform.localPosition = spriteHome + new Vector3(Random.Range(-amp, amp), 0f, 0f);
                    }
                    if (stateTime >= shakeTime) Enter(StalactiteState.Falling);
                    break;
                }
                case StalactiteState.Falling:
                    Fall(Time.deltaTime);
                    break;
                case StalactiteState.Shattering:
                {
                    Sprite s;
                    bool playing = HazardUtil.Once(HazardUtil.Range(frames, 4, 4), stateTime, shatterFrameTime, out s);
                    if (spriteRenderer != null && s != null) spriteRenderer.sprite = s;
                    if (!playing) Enter(StalactiteState.Gone);
                    break;
                }
            }
        }

        void Enter(StalactiteState next)
        {
            state = next;
            stateTime = 0f;
            switch (next)
            {
                case StalactiteState.Shaking:
                    if (onShake != null) onShake.Invoke();
                    GameAudio.PlayAt("stalactite_shake", transform.position);
                    break;
                case StalactiteState.Falling:
                    fallSpeed = 0f;
                    if (spriteRenderer != null)
                    {
                        spriteRenderer.transform.localPosition = spriteHome;
                        if (frames != null && frames.Length > 3) spriteRenderer.sprite = frames[3];
                    }
                    if (onFall != null) onFall.Invoke();
                    break;
                case StalactiteState.Shattering:
                    HazardUtil.Shake(0.05f, 0.1f);
                    if (onShatter != null) onShatter.Invoke();
                    GameAudio.PlayAt("stalactite_break", transform.position);
                    break;
                case StalactiteState.Gone:
                    if (spriteRenderer != null) spriteRenderer.enabled = false;
                    break;
            }
        }

        bool PlayerBelow()
        {
            if (!HazardUtil.PlayerInRect(activeRect)) return false;
            Vector2 p;
            if (!HazardUtil.TryPlayerPosition(out p)) return false;
            Vector2 tip = Tip;
            if (Mathf.Abs(p.x - tip.x) > triggerHalfWidth) return false;
            float below = tip.y - p.y;
            if (below < -0.2f || below > triggerRange) return false;
            // Línea libre hacia abajo: si hay roca entre la punta y el jugador, no reacciona.
            RaycastHit2D hit = Physics2D.Raycast(tip + Vector2.down * 0.05f, Vector2.down, triggerRange, HazardUtil.SolidMask);
            return hit.collider == null || hit.distance >= below - 0.3f;
        }

        void Fall(float dt)
        {
            fallSpeed = Mathf.Min(maxFallSpeed, fallSpeed + gravity * dt);
            float dy = fallSpeed * dt;
            Vector2 tip = Tip;
            RaycastHit2D hit = Physics2D.Raycast(tip, Vector2.down, dy + 0.05f, HazardUtil.SolidMask);
            if (hit.collider != null)
            {
                transform.position = new Vector3(transform.position.x, hit.point.y + length, transform.position.z);
                Enter(StalactiteState.Shattering);
                return;
            }
            transform.position += new Vector3(0f, -dy, 0f);
        }

        void FixedUpdate()
        {
            if (state == StalactiteState.Shattering || state == StalactiteState.Gone) return;
            PlayerDeathHandler p = HazardUtil.LivePlayer;
            if (p == null) return;
            // Hitbox: la mitad inferior de la estalactita (la punta); colgada es un poco más corta.
            float h = state == StalactiteState.Hanging || state == StalactiteState.Shaking ? length * 0.55f : length * 0.9f;
            Rect r = new Rect(transform.position.x - hitHalfWidth, transform.position.y - length, hitHalfWidth * 2f, h);
            if (HazardUtil.RectHitsPlayer(r, 0.04f)) p.Die();
        }

        public void ResetForRespawn()
        {
            state = StalactiteState.Hanging;
            stateTime = 0f;
            transform.position = home;
            if (spriteRenderer != null)
            {
                spriteRenderer.enabled = true;
                spriteRenderer.transform.localPosition = spriteHome;
                if (frames != null && frames.Length > 0) spriteRenderer.sprite = frames[0];
            }
        }

        void OnDrawGizmosSelected()
        {
            Gizmos.color = new Color(1f, 0.6f, 0.2f, 0.6f);
            Vector3 p = transform.position;
            Gizmos.DrawWireCube(new Vector3(p.x, p.y - length - triggerRange * 0.5f, 0f), new Vector3(triggerHalfWidth * 2f, triggerRange, 0.1f));
        }
    }
}
