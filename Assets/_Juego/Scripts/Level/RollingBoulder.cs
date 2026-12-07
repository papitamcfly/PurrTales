using UnityEngine;
using UnityEngine.Events;

namespace PurrTales
{
    /// <summary>
    /// Roca rodante. Espera quieta; cuando el jugador cruza su <see cref="RollingBoulderTrigger"/> tiembla
    /// (<see cref="rumbleTime"/> s de aviso), acelera y rueda siguiendo el suelo (físico sencillo: gravedad y
    /// pegado al piso). Mata al contacto. Se rompe al chocar con una pared, al tocar ácido/pinchos, al caer fuera
    /// del nivel o al llegar a <see cref="endX"/>. Se restaura al reaparecer.
    /// Cuadros (N1_Roca_Rodante, 32x32): 0-7 rodando, 8-11 rotura. El objeto vive en el CENTRO de la roca.
    /// </summary>
    public class RollingBoulder : MonoBehaviour, ILevelResettable
    {
        public enum BoulderState { Waiting, Rumble, Rolling, Shattering, Gone }

        public SpriteRenderer spriteRenderer;
        public Sprite[] rollFrames;
        public Sprite[] shatterFrames;
        [Tooltip("Radio de la roca (unidades). 32x32 px = 1 de radio.")]
        public float radius = 1f;
        [Tooltip("Porción del radio que mata (hitbox un poco más pequeño que el dibujo).")]
        [Range(0.5f, 1f)] public float hitScale = 0.85f;
        [Tooltip("+1 rueda a la derecha, -1 a la izquierda.")]
        public int direction = 1;
        public float speed = 6.5f;
        public float acceleration = 12f;
        public float rumbleTime = 0.7f;
        public float rumbleShake = 0.06f;
        public float gravity = 30f;
        [Tooltip("Coordenada X (mundo) donde se rompe aunque no haya chocado (0 = sin límite).")]
        public float endX = 0f;
        [Tooltip("Si cae por debajo de esta altura (mundo) se rompe.")]
        public float killY = -50f;
        [Tooltip("Metros de rodadura por cuadro de animación.")]
        public float distancePerFrame = 0.45f;
        public float shatterFrameTime = 0.07f;
        public UnityEvent onRumble;
        public UnityEvent onRoll;
        public UnityEvent onShatter;

        public BoulderState State { get { return state; } }

        BoulderState state = BoulderState.Waiting;
        Vector3 home;
        Vector3 spriteHome;
        float stateTime;
        float vx;
        float vy;
        float travelled;

        void Awake()
        {
            home = transform.position;
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
            if (spriteRenderer != null) spriteHome = spriteRenderer.transform.localPosition;
            HazardRegistry.Register(this, "boulder", "ROCA RODANTE", "CORRE: SE ROMPE CONTRA LA PARED - NO TE ALCANCES");
        }

        void OnEnable() { LevelSession.Register(this); }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            HazardRegistry.Unregister(this);
        }

        /// <summary>La llama el trigger: empieza el aviso y luego rueda.</summary>
        public void Release()
        {
            if (state != BoulderState.Waiting) return;
            Enter(BoulderState.Rumble);
        }

        void Enter(BoulderState next)
        {
            state = next;
            stateTime = 0f;
            switch (next)
            {
                case BoulderState.Rumble:
                    if (onRumble != null) onRumble.Invoke();
                    GameAudio.PlayAt("boulder_rumble", transform.position);
                    break;
                case BoulderState.Rolling:
                    vx = 0f;
                    vy = 0f;
                    if (spriteRenderer != null) spriteRenderer.transform.localPosition = spriteHome;
                    if (onRoll != null) onRoll.Invoke();
                    break;
                case BoulderState.Shattering:
                    HazardUtil.Shake(0.1f, 0.2f);
                    if (onShatter != null) onShatter.Invoke();
                    GameAudio.PlayAt("boulder_break", transform.position);
                    break;
                case BoulderState.Gone:
                    if (spriteRenderer != null) spriteRenderer.enabled = false;
                    break;
            }
        }

        void Update()
        {
            stateTime += Time.deltaTime;
            switch (state)
            {
                case BoulderState.Waiting:
                    if (spriteRenderer != null && rollFrames != null && rollFrames.Length > 0) spriteRenderer.sprite = rollFrames[0];
                    break;
                case BoulderState.Rumble:
                {
                    if (spriteRenderer != null)
                        spriteRenderer.transform.localPosition = spriteHome + new Vector3(Random.Range(-rumbleShake, rumbleShake), Random.Range(-rumbleShake, rumbleShake) * 0.5f, 0f);
                    if (Mathf.FloorToInt(stateTime * 12f) != Mathf.FloorToInt((stateTime - Time.deltaTime) * 12f)) HazardUtil.Shake(0.04f, 0.1f);
                    if (stateTime >= rumbleTime) Enter(BoulderState.Rolling);
                    break;
                }
                case BoulderState.Rolling:
                    Roll(Time.deltaTime);
                    break;
                case BoulderState.Shattering:
                {
                    Sprite s;
                    bool playing = HazardUtil.Once(HazardUtil.Range(shatterFrames, 0, shatterFrames != null ? shatterFrames.Length : 1), stateTime, shatterFrameTime, out s);
                    if (spriteRenderer != null && s != null) spriteRenderer.sprite = s;
                    if (!playing) Enter(BoulderState.Gone);
                    break;
                }
            }
        }

        void Roll(float dt)
        {
            int mask = HazardUtil.SolidMask;
            vx = Mathf.MoveTowards(vx, direction * speed, acceleration * dt);
            Vector3 pos = transform.position;

            // Pared delante.
            if (Mathf.Abs(vx) > 0.1f)
            {
                Vector2 dir = new Vector2(Mathf.Sign(vx), 0f);
                RaycastHit2D wall = Physics2D.Raycast(new Vector2(pos.x, pos.y + radius * 0.2f), dir, radius + Mathf.Abs(vx) * dt + 0.05f, mask);
                if (wall.collider != null && wall.distance <= radius + Mathf.Abs(vx) * dt + 0.02f)
                {
                    // Un escalón pequeño (<= 0.5) se sube; una pared alta la rompe.
                    RaycastHit2D step = Physics2D.Raycast(new Vector2(pos.x, pos.y + radius * 0.2f + 0.6f), dir, radius + Mathf.Abs(vx) * dt + 0.05f, mask);
                    if (step.collider != null)
                    {
                        Enter(BoulderState.Shattering);
                        return;
                    }
                }
            }

            pos.x += vx * dt;

            // Suelo bajo la roca: tres rayos (centro y +/- medio radio) para no caerse al pisar el borde.
            vy -= gravity * dt;
            float newY = pos.y + vy * dt;
            float bestTarget = float.NegativeInfinity;
            for (int k = -1; k <= 1; k++)
            {
                float dx = k * radius * 0.5f;
                RaycastHit2D g = Physics2D.Raycast(new Vector2(pos.x + dx, pos.y + 0.3f), Vector2.down, radius + 1.3f, mask);
                if (g.collider == null) continue;
                float target = g.point.y + Mathf.Sqrt(Mathf.Max(0f, radius * radius - dx * dx));
                if (target > bestTarget) bestTarget = target;
            }
            if (bestTarget > float.NegativeInfinity && newY <= bestTarget)
            {
                newY = bestTarget;
                vy = 0f;
            }
            pos.y = newY;
            transform.position = pos;

            travelled += Mathf.Abs(vx) * dt;
            if (spriteRenderer != null && rollFrames != null && rollFrames.Length > 0)
            {
                int n = Mathf.FloorToInt(travelled / Mathf.Max(0.05f, distancePerFrame));
                int i = direction >= 0 ? n : -n;
                spriteRenderer.sprite = rollFrames[((i % rollFrames.Length) + rollFrames.Length) % rollFrames.Length];
            }

            bool pastEnd = endX != 0f && ((direction > 0 && pos.x >= endX) || (direction < 0 && pos.x <= endX));
            bool hazard = Physics2D.OverlapCircle(pos, radius * 0.55f, GameLayers.MaskOf(GameLayers.Hazard)) != null;
            if (pastEnd || hazard || pos.y < killY) Enter(BoulderState.Shattering);
        }

        void FixedUpdate()
        {
            if (state != BoulderState.Rolling) return;       // quieta o avisando no mata
            PlayerDeathHandler p = HazardUtil.LivePlayer;
            if (p != null && HazardUtil.CircleHitsPlayer(transform.position, radius * hitScale)) p.Die();
        }

        public void ResetForRespawn()
        {
            state = BoulderState.Waiting;
            stateTime = 0f;
            transform.position = home;
            vx = vy = travelled = 0f;
            if (spriteRenderer != null)
            {
                spriteRenderer.enabled = true;
                spriteRenderer.transform.localPosition = spriteHome;
                if (rollFrames != null && rollFrames.Length > 0) spriteRenderer.sprite = rollFrames[0];
            }
        }
    }
}
