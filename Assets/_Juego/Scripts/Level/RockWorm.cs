using UnityEngine;
using UnityEngine.Events;

namespace PurrTales
{
    /// <summary>
    /// Gusano de roca: emboscada. Oculto como un montículo inofensivo; cuando el jugador se acerca retumba
    /// (<see cref="rumbleTime"/> s de aviso con temblor), emerge y muerde (mata) durante <see cref="biteTime"/> s,
    /// se retrae y descansa <see cref="cooldown"/> s. El objeto vive en la base (centro, sobre el piso).
    /// Cuadros (N1_Gusano, 16x32): 0 montículo, 1-2 retumbar, 3-5 emerger, 6-7 mordisco en bucle, 8-9 retraerse.
    /// </summary>
    public class RockWorm : MonoBehaviour, ILevelResettable
    {
        public enum WormState { Hidden, Rumble, Emerge, Bite, Retract, Rest }

        public SpriteRenderer spriteRenderer;
        public Sprite[] frames;
        [Header("Detección")]
        [Tooltip("Distancia horizontal a la que despierta.")]
        public float triggerHalfWidth = 2.2f;
        [Tooltip("Altura sobre el piso hasta donde detecta al jugador.")]
        public float triggerHeight = 3.5f;
        [Header("Tiempos")]
        public float rumbleTime = 0.45f;
        public float emergeTime = 0.18f;
        public float biteTime = 1f;
        public float retractTime = 0.2f;
        public float cooldown = 1.5f;
        [Header("Mordida")]
        public float biteHalfWidth = 0.7f;
        public float biteHeight = 1.8f;
        public float rumbleShake = 0.04f;
        public RoomClock clock = new RoomClock();

        public UnityEvent onRumble;
        public UnityEvent onEmerge;
        public UnityEvent onRetract;

        public WormState State { get { return state; } }

        WormState state = WormState.Hidden;
        float stateTime;
        Vector3 spriteHome;

        void Awake()
        {
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
            if (spriteRenderer != null) spriteHome = spriteRenderer.transform.localPosition;
            HazardRegistry.Register(this, "worm", "GUSANO DE ROCA", "SI EL SUELO RETUMBA, ALÉJATE - MUERDE AL SALIR");
            Show(0);
        }

        void OnEnable() { LevelSession.Register(this); }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            HazardRegistry.Unregister(this);
        }

        void Show(int i)
        {
            if (spriteRenderer == null || frames == null || frames.Length == 0) return;
            spriteRenderer.sprite = frames[Mathf.Clamp(i, 0, frames.Length - 1)];
        }

        void Enter(WormState next)
        {
            state = next;
            stateTime = 0f;
            if (next == WormState.Rumble && onRumble != null) onRumble.Invoke();
            if (next == WormState.Rumble) GameAudio.PlayAt("worm_rumble", transform.position);
            if (next == WormState.Emerge) GameAudio.PlayAt("worm_bite", transform.position);
            else if (next == WormState.Emerge)
            {
                HazardUtil.Shake(0.07f, 0.12f);
                if (onEmerge != null) onEmerge.Invoke();
            }
            else if (next == WormState.Retract && onRetract != null) onRetract.Invoke();
            if (spriteRenderer != null && next != WormState.Rumble) spriteRenderer.transform.localPosition = spriteHome;
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (!clock.Tick(dt)) return;
            stateTime += dt;
            switch (state)
            {
                case WormState.Hidden:
                    Show(0);
                    if (PlayerNear()) Enter(WormState.Rumble);
                    break;
                case WormState.Rumble:
                {
                    Show(1 + (Mathf.FloorToInt(stateTime * 14f) % 2));
                    if (spriteRenderer != null)
                        spriteRenderer.transform.localPosition = spriteHome + new Vector3(Random.Range(-rumbleShake, rumbleShake), 0f, 0f);
                    if (Mathf.FloorToInt(stateTime * 10f) != Mathf.FloorToInt((stateTime - dt) * 10f)) HazardUtil.Shake(0.03f, 0.08f);
                    if (stateTime >= rumbleTime) Enter(WormState.Emerge);
                    break;
                }
                case WormState.Emerge:
                    Show(3 + Mathf.Min(2, Mathf.FloorToInt(stateTime / Mathf.Max(0.01f, emergeTime) * 3f)));
                    if (stateTime >= emergeTime) Enter(WormState.Bite);
                    break;
                case WormState.Bite:
                    Show(6 + (Mathf.FloorToInt(stateTime * 8f) % 2));
                    if (stateTime >= biteTime) Enter(WormState.Retract);
                    break;
                case WormState.Retract:
                    Show(8 + Mathf.Min(1, Mathf.FloorToInt(stateTime / Mathf.Max(0.01f, retractTime) * 2f)));
                    if (stateTime >= retractTime) Enter(WormState.Rest);
                    break;
                case WormState.Rest:
                    Show(0);
                    if (stateTime >= cooldown) Enter(WormState.Hidden);
                    break;
            }
        }

        bool PlayerNear()
        {
            Vector2 p;
            if (!HazardUtil.TryPlayerPosition(out p)) return false;
            Vector3 b = transform.position;
            return Mathf.Abs(p.x - b.x) <= triggerHalfWidth && p.y >= b.y - 0.5f && p.y <= b.y + triggerHeight;
        }

        void FixedUpdate()
        {
            bool armed = state == WormState.Bite
                || (state == WormState.Emerge && stateTime >= emergeTime * 0.5f)
                || (state == WormState.Retract && stateTime < retractTime * 0.4f);
            if (!armed) return;
            PlayerDeathHandler p = HazardUtil.LivePlayer;
            if (p == null) return;
            Vector3 b = transform.position;
            Rect r = new Rect(b.x - biteHalfWidth, b.y, biteHalfWidth * 2f, biteHeight);
            if (HazardUtil.RectHitsPlayer(r, 0.05f)) p.Die();
        }

        public void ResetForRespawn()
        {
            clock.Reset();
            state = WormState.Hidden;
            stateTime = 0f;
            if (spriteRenderer != null) spriteRenderer.transform.localPosition = spriteHome;
            Show(0);
        }

        void OnDrawGizmosSelected()
        {
            Vector3 b = transform.position;
            Gizmos.color = new Color(1f, 0.5f, 0.2f, 0.5f);
            Gizmos.DrawWireCube(b + new Vector3(0f, triggerHeight * 0.5f, 0f), new Vector3(triggerHalfWidth * 2f, triggerHeight, 0.1f));
            Gizmos.color = new Color(1f, 0.1f, 0.1f, 0.7f);
            Gizmos.DrawWireCube(b + new Vector3(0f, biteHeight * 0.5f, 0f), new Vector3(biteHalfWidth * 2f, biteHeight, 0.1f));
        }
    }
}
