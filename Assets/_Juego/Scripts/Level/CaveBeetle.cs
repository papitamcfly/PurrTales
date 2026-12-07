using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;

namespace PurrTales
{
    /// <summary>
    /// Escarabajo de las grutas: repta pegado a las superficies (piso, paredes, techos) y rodea las esquinas.
    /// Tocarlo mata; atravesarlo con el dash lo derrota y RECARGA el dash. Revive al reaparecer.
    /// Con <see cref="leash"/> > 0 solo recorre ese tramo y da la vuelta (ida y vuelta); con 0 sigue la superficie sin parar.
    /// Cuadros (N1_Escarabajo): 0-3 caminando, 4-7 muerte. Se coloca con el centro a <see cref="bodyRadius"/> de la superficie.
    /// </summary>
    [RequireComponent(typeof(CircleCollider2D))]
    public class CaveBeetle : MonoBehaviour, ILevelResettable
    {
        public SpriteRenderer spriteRenderer;
        public Sprite[] walkFrames;
        public Sprite[] deathFrames;
        public float frameDuration = 0.12f;
        public float speed = 1.8f;
        [Tooltip("Distancia del centro a la superficie (mitad del cuerpo).")]
        public float bodyRadius = 0.4f;
        [Tooltip("Largo del tramo de ida y vuelta (0 = recorre la superficie sin dar la vuelta).")]
        public float leash = 0f;
        [Tooltip("Normal inicial: hacia dónde \"mira\" el lomo (arriba = camina sobre el piso).")]
        public Vector2 startNormal = Vector2.up;
        [Tooltip("Dirección inicial de avance (perpendicular a la normal).")]
        public Vector2 startDirection = Vector2.right;
        public RoomClock clock = new RoomClock();
        public UnityEvent onDefeated;

        static readonly List<CaveBeetle> all = new List<CaveBeetle>();
        public static IList<CaveBeetle> All { get { return all; } }
        public bool Alive { get { return alive; } }

        CircleCollider2D col;
        Vector2 home;
        Vector2 homeNormal;
        Vector2 homeDirection;
        Vector2 normal;
        Vector2 dir;
        float travelled;
        bool alive = true;
        float defeatTime;
        float animTimer;

        void Awake()
        {
            col = GetComponent<CircleCollider2D>();
            col.isTrigger = true;
            HazardUtil.EnsureKinematic(gameObject);
            home = transform.position;
            homeNormal = startNormal.normalized;
            homeDirection = startDirection.normalized;
            normal = homeNormal;
            dir = homeDirection;
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
            Orient();
            HazardRegistry.Register(this, "beetle", "ESCARABAJO", "REPTA POR PISOS, PAREDES Y TECHOS - CON DASH LO DERROTAS");
        }

        void OnEnable() { LevelSession.Register(this); all.Add(this); }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            all.Remove(this);
            HazardRegistry.Unregister(this);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            animTimer += dt;
            if (alive)
            {
                if (clock.Tick(dt)) Crawl(dt);
                if (spriteRenderer != null)
                {
                    Sprite s = HazardUtil.Loop(walkFrames, animTimer, frameDuration);
                    if (s != null) spriteRenderer.sprite = s;
                }
            }
            else if (spriteRenderer != null && spriteRenderer.enabled)
            {
                Sprite s;
                bool playing = HazardUtil.Once(deathFrames, Time.time - defeatTime, 0.08f, out s);
                if (s != null) spriteRenderer.sprite = s;
                if (!playing) spriteRenderer.enabled = false;
            }
        }

        void Crawl(float dt)
        {
            int mask = HazardUtil.CrawlMask;
            float step = speed * dt;
            Vector2 pos = transform.position;
            float r = bodyRadius;

            // Obstáculo al frente: esquina interior, se sube a la nueva superficie.
            RaycastHit2D ahead = Physics2D.Raycast(pos, dir, r + step + 0.02f, mask);
            if (ahead.collider != null)
            {
                pos = ahead.point - dir * r;
                Vector2 newNormal = -dir;
                dir = normal;
                normal = newNormal;
            }
            else
            {
                Vector2 next = pos + dir * step;
                RaycastHit2D under = Physics2D.Raycast(next + normal * 0.1f, -normal, r + 0.1f + 0.2f, mask);
                if (under.collider != null)
                {
                    pos = under.point + normal * r;
                }
                else
                {
                    // Esquina exterior: rodea el borde hacia la cara de abajo.
                    pos = next + dir * r - normal * r;
                    Vector2 newDir = -normal;
                    normal = dir;
                    dir = newDir;
                }
                travelled += step;
            }
            transform.position = new Vector3(pos.x, pos.y, transform.position.z);

            if (leash > 0f && travelled >= leash)
            {
                dir = -dir;
                travelled = 0f;
            }
            Orient();
        }

        void Orient()
        {
            if (spriteRenderer == null) return;
            float angle = Mathf.Atan2(normal.y, normal.x) * Mathf.Rad2Deg - 90f;
            spriteRenderer.transform.localRotation = Quaternion.Euler(0f, 0f, angle);
            Vector2 forward = new Vector2(normal.y, -normal.x);     // "derecha" del sprite
            spriteRenderer.flipX = Vector2.Dot(dir, forward) < 0f;
        }

        void OnTriggerEnter2D(Collider2D other) { Touch(other); }
        void OnTriggerStay2D(Collider2D other) { Touch(other); }

        void Touch(Collider2D other)
        {
            if (!alive) return;
            PlayerDeathHandler player = HazardUtil.FromCollider(other);
            if (player == null) return;
            if (HazardUtil.IsDashing(player))
            {
                alive = false;
                col.enabled = false;
                defeatTime = Time.time;
                if (onDefeated != null) onDefeated.Invoke();
                GameAudio.PlayAt("beetle_defeat", transform.position);
                HazardUtil.DashRefill(player, transform.position);
            }
            else
            {
                player.Die();
            }
        }

        public void ResetForRespawn()
        {
            alive = true;
            col.enabled = true;
            clock.Reset();
            transform.position = new Vector3(home.x, home.y, transform.position.z);
            normal = homeNormal;
            dir = homeDirection;
            travelled = 0f;
            if (spriteRenderer != null)
            {
                spriteRenderer.enabled = true;
                if (walkFrames != null && walkFrames.Length > 0) spriteRenderer.sprite = walkFrames[0];
            }
            Orient();
        }
    }
}
