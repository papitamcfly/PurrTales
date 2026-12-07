using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;

namespace PurrTales
{
    /// <summary>
    /// Araña de las grutas, colgada de un hilo desde un ancla en el techo (el objeto vive en el ancla).
    ///  · Ambush: en reposo tiembla al ver al jugador debajo (<see cref="telegraphTime"/>), se lanza rápido hasta
    ///    <see cref="maxLength"/>, hace una pausa y sube despacio.
    ///  · YoYo: sube y baja periódicamente (con <see cref="startOffset"/> para desfasar varias arañas).
    /// Tocarla mata; atravesarla con el dash la derrota y RECARGA el dash (como el murciélago). Revive al reaparecer.
    /// Cuadros (N1_Arana, 16x16): 0-3 colgada, 4-5 ataque, 6-7 subiendo, 8-11 muerte. Hilo: N1_Arana_Hilo (mosaico vertical).
    /// </summary>
    [RequireComponent(typeof(CircleCollider2D))]
    public class CaveSpider : MonoBehaviour, ILevelResettable
    {
        public enum SpiderMode { Ambush, YoYo }
        enum Phase { Idle, Telegraph, Drop, Pause, Climb }

        public SpiderMode mode = SpiderMode.Ambush;
        public SpriteRenderer bodyRenderer;
        public SpriteRenderer threadRenderer;
        public Sprite[] idleFrames;
        public Sprite[] attackFrames;
        public Sprite[] climbFrames;
        public Sprite[] deathFrames;
        public Sprite threadSprite;
        public float frameDuration = 0.14f;

        [Header("Patrón")]
        [Tooltip("Largo máximo del hilo (unidades desde el ancla hasta el centro de la araña).")]
        public float maxLength = 5f;
        [Tooltip("Largo en reposo (colgada cerca del techo).")]
        public float restLength = 0.6f;
        public float dropSpeed = 16f;
        public float climbSpeed = 2.4f;
        public float pauseTime = 0.5f;
        [Tooltip("Aviso: tiembla este tiempo antes de lanzarse.")]
        public float telegraphTime = 0.3f;
        [Tooltip("Ambush: mitad del ancho de la zona de detección bajo el ancla.")]
        public float triggerHalfWidth = 1.3f;
        [Tooltip("Ambush: segundos antes de poder volver a lanzarse.")]
        public float cooldown = 0.6f;
        [Tooltip("YoYo: segundos en reposo arriba entre bajadas.")]
        public float idleTime = 1.4f;
        [Tooltip("YoYo: adelanta el ciclo estos segundos.")]
        public float startOffset = 0f;
        public float hitRadius = 0.38f;
        public RoomClock clock = new RoomClock();

        public UnityEvent onTelegraph;
        public UnityEvent onDrop;
        public UnityEvent onDefeated;

        static readonly List<CaveSpider> all = new List<CaveSpider>();
        public static IList<CaveSpider> All { get { return all; } }
        public bool Alive { get { return alive; } }

        CircleCollider2D col;
        Phase phase = Phase.Idle;
        float phaseTime;
        float length;
        bool alive = true;
        float defeatTime;
        float cooldownUntilClock;
        float animTimer;
        float fallbackPhase;

        void Awake()
        {
            col = GetComponent<CircleCollider2D>();
            col.isTrigger = true;
            col.radius = hitRadius;
            HazardUtil.EnsureKinematic(gameObject);
            length = restLength;
            if (bodyRenderer == null) bodyRenderer = GetComponentInChildren<SpriteRenderer>();
            fallbackPhase = Random.value * 10f;
            Layout();
            HazardRegistry.Register(this, "spider", "ARAÑA DE LAS GRUTAS", "SE LANZA SI PASAS DEBAJO - TOCARLA MATA, CON DASH LA DERROTAS");
        }

        void OnEnable() { LevelSession.Register(this); all.Add(this); }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            all.Remove(this);
            HazardRegistry.Unregister(this);
        }

        float Cycle { get { return idleTime + telegraphTime + (maxLength - restLength) / Mathf.Max(0.1f, dropSpeed) + pauseTime + (maxLength - restLength) / Mathf.Max(0.1f, climbSpeed); } }

        void Update()
        {
            float dt = Time.deltaTime;
            animTimer += dt;
            if (alive)
            {
                if (clock.Tick(dt))
                {
                    if (mode == SpiderMode.YoYo) UpdateYoYo(); else UpdateAmbush(dt);
                }
                Animate();
            }
            else if (bodyRenderer != null && bodyRenderer.enabled)
            {
                Sprite s;
                bool playing = HazardUtil.Once(deathFrames, Time.time - defeatTime, 0.07f, out s);
                if (s != null) bodyRenderer.sprite = s;
                if (!playing)
                {
                    bodyRenderer.enabled = false;
                    if (threadRenderer != null) threadRenderer.enabled = false;
                }
            }
            Layout();
        }

        // ---------------------------------------------------------------- patrones

        void SetPhase(Phase next)
        {
            phase = next;
            phaseTime = 0f;
            if (next == Phase.Telegraph && onTelegraph != null) onTelegraph.Invoke();
            if (next == Phase.Drop && onDrop != null) onDrop.Invoke();
            if (next == Phase.Drop) GameAudio.PlayAt("spider_drop", transform.position);
        }

        void UpdateAmbush(float dt)
        {
            phaseTime += dt;
            switch (phase)
            {
                case Phase.Idle:
                    length = restLength;
                    if (clock.Elapsed >= cooldownUntilClock && PlayerBelow()) SetPhase(Phase.Telegraph);
                    break;
                case Phase.Telegraph:
                    length = restLength;
                    if (phaseTime >= telegraphTime) SetPhase(Phase.Drop);
                    break;
                case Phase.Drop:
                    length = Mathf.MoveTowards(length, maxLength, dropSpeed * dt);
                    if (length >= maxLength - 0.001f) SetPhase(Phase.Pause);
                    break;
                case Phase.Pause:
                    if (phaseTime >= pauseTime) SetPhase(Phase.Climb);
                    break;
                case Phase.Climb:
                    length = Mathf.MoveTowards(length, restLength, climbSpeed * dt);
                    if (length <= restLength + 0.001f)
                    {
                        cooldownUntilClock = clock.Elapsed + cooldown;
                        SetPhase(Phase.Idle);
                    }
                    break;
            }
        }

        void UpdateYoYo()
        {
            float t = Mathf.Repeat(clock.Elapsed + startOffset, Cycle);
            float travel = maxLength - restLength;
            float dropT = travel / Mathf.Max(0.1f, dropSpeed);
            float climbT = travel / Mathf.Max(0.1f, climbSpeed);
            Phase next;
            if (t < idleTime) { next = Phase.Idle; length = restLength; }
            else if ((t -= idleTime) < telegraphTime) { next = Phase.Telegraph; length = restLength; }
            else if ((t -= telegraphTime) < dropT) { next = Phase.Drop; length = restLength + t * dropSpeed; }
            else if ((t -= dropT) < pauseTime) { next = Phase.Pause; length = maxLength; }
            else { t -= pauseTime; next = Phase.Climb; length = Mathf.Max(restLength, maxLength - t * climbSpeed); }
            if (next != phase) SetPhase(next);
        }

        bool PlayerBelow()
        {
            Vector2 p;
            if (!HazardUtil.TryPlayerPosition(out p)) return false;
            Vector2 anchor = transform.position;
            if (Mathf.Abs(p.x - anchor.x) > triggerHalfWidth) return false;
            float below = anchor.y - p.y;
            if (below < 0.3f || below > maxLength + 1.2f) return false;
            RaycastHit2D hit = Physics2D.Raycast(anchor + Vector2.down * 0.2f, Vector2.down, below, HazardUtil.SolidMask);
            return hit.collider == null;
        }

        // ---------------------------------------------------------------- dibujo

        void Animate()
        {
            if (bodyRenderer == null) return;
            Sprite[] set = idleFrames;
            if (phase == Phase.Drop || phase == Phase.Pause) set = attackFrames != null && attackFrames.Length > 0 ? attackFrames : idleFrames;
            else if (phase == Phase.Climb) set = climbFrames != null && climbFrames.Length > 0 ? climbFrames : idleFrames;
            float dur = phase == Phase.Telegraph ? frameDuration * 0.5f : frameDuration;
            Sprite s = HazardUtil.Loop(set, animTimer + fallbackPhase, dur);
            if (s != null) bodyRenderer.sprite = s;
        }

        void Layout()
        {
            Vector3 shake = Vector3.zero;
            if (alive && phase == Phase.Telegraph)
            {
                float amp = 0.05f;
                shake = new Vector3(Random.Range(-amp, amp), 0f, 0f);
            }
            if (bodyRenderer != null) bodyRenderer.transform.localPosition = new Vector3(0f, -length - 0.5f, 0f) + shake;
            col.offset = new Vector2(0f, -length - 0.5f);
            if (threadRenderer != null)
            {
                bool show = alive || (bodyRenderer != null && bodyRenderer.enabled);
                threadRenderer.enabled = show && length > 0.05f;
                if (threadRenderer.enabled)
                {
                    HazardUtil.SetTiled(threadRenderer, threadSprite != null ? threadSprite : threadRenderer.sprite, new Vector2(1f, length));
                    threadRenderer.transform.localPosition = new Vector3(0f, -length * 0.5f, 0f);
                }
            }
        }

        // ---------------------------------------------------------------- contacto

        void OnTriggerEnter2D(Collider2D other) { Touch(other); }
        void OnTriggerStay2D(Collider2D other) { Touch(other); }

        void Touch(Collider2D other)
        {
            if (!alive) return;
            PlayerDeathHandler player = HazardUtil.FromCollider(other);
            if (player == null) return;
            if (HazardUtil.IsDashing(player))
            {
                Defeat();
                HazardUtil.DashRefill(player, transform.position + new Vector3(0f, -length - 0.5f, 0f));
            }
            else
            {
                player.Die();
            }
        }

        void Defeat()
        {
            alive = false;
            col.enabled = false;
            defeatTime = Time.time;
            if (onDefeated != null) onDefeated.Invoke();
            GameAudio.PlayAt("spider_defeat", transform.position + new Vector3(0f, -length, 0f));
        }

        public void ResetForRespawn()
        {
            alive = true;
            col.enabled = true;
            clock.Reset();
            phase = Phase.Idle;
            phaseTime = 0f;
            cooldownUntilClock = 0f;
            length = restLength;
            if (bodyRenderer != null)
            {
                bodyRenderer.enabled = true;
                if (idleFrames != null && idleFrames.Length > 0) bodyRenderer.sprite = idleFrames[0];
            }
            Layout();
        }

        void OnDrawGizmosSelected()
        {
            Gizmos.color = new Color(0.9f, 0.4f, 1f, 0.6f);
            Vector3 a = transform.position;
            Gizmos.DrawLine(a, a + Vector3.down * maxLength);
            Gizmos.DrawWireCube(a + Vector3.down * (maxLength * 0.5f), new Vector3(triggerHalfWidth * 2f, maxLength, 0.1f));
        }
    }
}
