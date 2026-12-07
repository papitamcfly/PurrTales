using UnityEngine;

namespace PurrTales
{
    public enum BossSpellKind
    {
        /// <summary>Orbe rastreador: persigue al gato unos segundos.</summary>
        Seeker,
        /// <summary>Meteoro: aviso en el piso y cae en línea recta desde la bóveda.</summary>
        Meteor,
        /// <summary>Saeta: va en línea recta (abanicos y ráfagas en círculo).</summary>
        Bolt
    }

    /// <summary>
    /// Hechizo del Villano (Sala 19). Es un cuerpo dinámico sin gravedad con <see cref="PortalTraveler"/>, así que
    /// cruza los portales igual que el gato. Al salir por un portal queda DEVUELTO: cambia a dorado, ya no daña al
    /// gato y persigue al Villano; si lo alcanza le quita escudo.
    /// </summary>
    [RequireComponent(typeof(Rigidbody2D))]
    public class BossSpell : MonoBehaviour
    {
        public SpriteRenderer spriteRenderer;
        public SpriteRenderer glow;
        public SpriteRenderer marker;

        VillainBoss boss;
        Rigidbody2D rb;
        BossSpellKind kind;
        Vector2 dir;
        float speed;
        float turnRate;
        float homingTime;
        float life;
        float age;
        float warnTime;
        float animTimer;
        bool returned;
        bool dying;
        float dieTimer;
        Vector2 startPos;

        const float Radius = 0.3f;
        static readonly Color HostileGlow = new Color(1f, 0.3f, 0.42f, 0.5f);
        static readonly Color ReturnedGlow = new Color(1f, 0.9f, 0.45f, 0.6f);
        static readonly Color MeteorGlow = new Color(0.8f, 0.45f, 1f, 0.5f);
        static readonly Color WarnColor = new Color(1f, 0.3f, 0.4f, 0.55f);

        public bool Returned { get { return returned; } }
        public bool Alive { get { return !dying; } }
        public BossSpellKind Kind { get { return kind; } }

        /// <summary>Crea un hechizo. <paramref name="warn"/> &gt; 0 deja un aviso en el piso antes de que caiga (meteoros).</summary>
        public static BossSpell Spawn(VillainBoss owner, BossSpellKind kind, Vector2 pos, Vector2 dir, float speed, float warn)
        {
            var go = new GameObject("Hechizo_" + kind);
            go.layer = 2; // Ignore Raycast: el rayo de la pistola lo atraviesa
            go.transform.position = new Vector3(pos.x, pos.y, 0f);

            var body = go.AddComponent<Rigidbody2D>();
            body.bodyType = RigidbodyType2D.Dynamic;
            body.gravityScale = 0f;
            body.freezeRotation = true;
            body.collisionDetectionMode = CollisionDetectionMode2D.Continuous;
            body.interpolation = RigidbodyInterpolation2D.Interpolate;

            var col = go.AddComponent<CircleCollider2D>();
            col.isTrigger = true;
            col.radius = Radius;

            var trav = go.AddComponent<PortalTraveler>();
            trav.rb = body;

            var spell = go.AddComponent<BossSpell>();
            spell.Init(owner, kind, pos, dir, speed, warn);
            return spell;
        }

        void Init(VillainBoss owner, BossSpellKind k, Vector2 pos, Vector2 d, float spd, float warn)
        {
            boss = owner;
            rb = GetComponent<Rigidbody2D>();
            kind = k;
            dir = d.sqrMagnitude > 1e-4f ? d.normalized : Vector2.down;
            speed = spd;
            startPos = pos;
            warnTime = warn;
            life = k == BossSpellKind.Seeker ? 7.5f : 6f;
            homingTime = k == BossSpellKind.Seeker ? 3.6f : 0f;
            turnRate = 115f;

            Material mat = owner != null && owner.spriteRenderer != null ? owner.spriteRenderer.sharedMaterial : null;
            spriteRenderer = NewChild("Sprite", 16, mat);
            if (owner != null && owner.glowSprite != null)
            {
                glow = NewChild("Brillo", 14, mat);
                glow.sprite = owner.glowSprite;
                glow.transform.localScale = new Vector3(1.6f, 1.6f, 1f);
                glow.color = k == BossSpellKind.Meteor ? MeteorGlow : HostileGlow;
            }
            if (warn > 0f && owner != null && owner.glowSprite != null)
            {
                // Aviso: una mancha roja en el piso, en la columna donde caerá.
                marker = NewChild("Aviso", 3, mat);
                marker.sprite = owner.glowSprite;
                marker.transform.SetParent(null, true);
                marker.transform.position = new Vector3(pos.x, owner.FloorY + 0.25f, 0f);
                marker.transform.localScale = new Vector3(1.8f, 0.7f, 1f);
                marker.color = WarnColor;
                spriteRenderer.enabled = false;
                if (glow != null) glow.enabled = false;
                rb.simulated = false;
            }
            UpdateSprite();
        }

        SpriteRenderer NewChild(string n, int order, Material mat)
        {
            var go = new GameObject(n);
            go.transform.SetParent(transform, false);
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sortingOrder = order;
            if (mat != null) sr.sharedMaterial = mat;
            return sr;
        }

        void OnEnable()
        {
            if (PortalManager.Instance != null) PortalManager.Instance.Teleported += OnTeleported;
        }

        void OnDisable()
        {
            if (PortalManager.Instance != null) PortalManager.Instance.Teleported -= OnTeleported;
        }

        void OnDestroy()
        {
            if (marker != null) Destroy(marker.gameObject);
        }

        void OnTeleported(Portal entry, Portal exit, Rigidbody2D body)
        {
            if (body != rb || dying) return;
            dir = exit != null ? exit.ExitDirection : dir;
            if (!returned)
            {
                returned = true;
                speed = 15f;
                turnRate = 560f;
                life = 4f;
                age = 0f;
                if (glow != null) glow.color = ReturnedGlow;
                if (boss != null) boss.OnSpellReturned(this);
            }
        }

        void FixedUpdate()
        {
            if (dying) return;
            float dt = Time.fixedDeltaTime;
            age += dt;

            if (warnTime > 0f)
            {
                if (age < warnTime)
                {
                    if (marker != null)
                    {
                        float pulse = 0.55f + 0.35f * Mathf.Sin(age * 22f);
                        Color c = WarnColor;
                        c.a = pulse;
                        marker.color = c;
                    }
                    return;
                }
                warnTime = 0f;
                age = 0f;
                rb.simulated = true;
                rb.position = startPos;
                spriteRenderer.enabled = true;
                if (glow != null) glow.enabled = true;
                if (marker != null) { Destroy(marker.gameObject); marker = null; }
            }

            Vector2 pos = rb.position;
            Vector2 target;
            bool steer = false;
            if (returned)
            {
                if (boss != null && boss.CanBeStruckBySpells) { target = boss.Center; steer = true; }
                else target = pos + dir;
            }
            else if (kind == BossSpellKind.Seeker && age < homingTime)
            {
                Vector2 pp;
                if (HazardUtil.TryPlayerPosition(out pp) && (pp - pos).sqrMagnitude > 1.4f) { target = pp; steer = true; }
                else target = pos + dir;
            }
            else target = pos + dir;

            if (steer)
            {
                Vector2 want = (target - pos).normalized;
                float ang = Vector2.SignedAngle(dir, want);
                float step = turnRate * dt;
                ang = Mathf.Clamp(ang, -step, step);
                dir = (Quaternion.Euler(0f, 0f, ang) * dir).normalized;
            }
            if (kind == BossSpellKind.Meteor && !returned) speed = Mathf.Min(speed + 18f * dt, 16f);

            rb.linearVelocity = dir * speed;

            // Choques
            if (!returned)
            {
                if (HazardUtil.CircleHitsPlayer(pos, Radius))
                {
                    PlayerDeathHandler p = HazardUtil.LivePlayer;
                    if (p != null) p.Die();
                    Explode();
                    return;
                }
            }
            else if (boss != null && boss.TryStrikeWithSpell(this, pos, Radius))
            {
                Explode();
                return;
            }

            if (age > 0.05f && Physics2D.OverlapCircle(pos, Radius * 0.6f, HazardUtil.CrawlMask) != null)
            {
                Explode();
                return;
            }
            if (age > life || (boss != null && !boss.arenaBounds.Contains(pos))) Explode();
        }

        void Update()
        {
            animTimer += Time.deltaTime;
            if (dying)
            {
                dieTimer += Time.deltaTime;
                Sprite sp;
                if (boss != null && HazardUtil.Once(boss.burstFrames, dieTimer, 0.06f, out sp))
                {
                    if (spriteRenderer != null) spriteRenderer.sprite = sp;
                    if (glow != null) glow.color = new Color(glow.color.r, glow.color.g, glow.color.b, glow.color.a * 0.85f);
                }
                else Destroy(gameObject);
                return;
            }
            UpdateSprite();
            if (glow != null)
            {
                float s = 1.5f + 0.2f * Mathf.Sin(animTimer * 14f);
                glow.transform.localScale = new Vector3(s, s, 1f);
            }
        }

        void UpdateSprite()
        {
            if (spriteRenderer == null || boss == null) return;
            Sprite[] frames = returned ? boss.returnedSpellFrames
                : (kind == BossSpellKind.Meteor ? boss.meteorFrames : boss.hostileSpellFrames);
            Sprite sp = HazardUtil.Loop(frames, animTimer, 0.08f);
            if (sp != null) spriteRenderer.sprite = sp;
            if (kind == BossSpellKind.Meteor && !returned) spriteRenderer.transform.localRotation = Quaternion.identity;
            else if (kind == BossSpellKind.Meteor) spriteRenderer.transform.localRotation = Quaternion.Euler(0f, 0f, Vector2.SignedAngle(Vector2.down, dir));
        }

        /// <summary>Se deshace con un estallido (también lo usa el Villano para limpiar la arena).</summary>
        public void Explode()
        {
            if (dying) return;
            dying = true;
            dieTimer = 0f;
            if (rb != null)
            {
                rb.linearVelocity = Vector2.zero;
                rb.simulated = false;
            }
            if (marker != null) { Destroy(marker.gameObject); marker = null; }
            if (spriteRenderer != null) { spriteRenderer.enabled = true; spriteRenderer.transform.localRotation = Quaternion.identity; }
            if (boss != null) boss.ForgetSpell(this);
        }
    }
}
