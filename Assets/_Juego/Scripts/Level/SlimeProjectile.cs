using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Gota de ácido que escupe la baba: sigue un arco con gravedad, mata al tocar al jugador y salpica al chocar.
    /// Cuadros (N1_Proyectil_Baba, 8x8): 0-3 gota en bucle, 4-6 salpicadura.
    /// Se crea con <see cref="Spawn"/>; desaparece al reaparecer el jugador.
    /// </summary>
    public class SlimeProjectile : MonoBehaviour, ILevelResettable
    {
        public SpriteRenderer spriteRenderer;
        public Sprite[] frames;
        public Vector2 velocity;
        public float gravity = 16f;
        public float radius = 0.2f;
        public float lifeTime = 4f;
        public float frameDuration = 0.08f;
        public float splashFrameDuration = 0.07f;

        bool splashing;
        float splashStart;
        float age;

        /// <summary>Crea una gota en <paramref name="position"/> con la velocidad dada.</summary>
        public static SlimeProjectile Spawn(Vector2 position, Vector2 velocity, Sprite[] frames, Material material, int sortingOrder, float gravity)
        {
            GameObject go = new GameObject("Baba_Proyectil");
            go.transform.position = position;
            SpriteRenderer sr = go.AddComponent<SpriteRenderer>();
            sr.sortingOrder = sortingOrder;
            if (material != null) sr.sharedMaterial = material;
            if (frames != null && frames.Length > 0) sr.sprite = frames[0];
            SlimeProjectile p = go.AddComponent<SlimeProjectile>();
            p.spriteRenderer = sr;
            p.frames = frames;
            p.velocity = velocity;
            p.gravity = gravity;
            return p;
        }

        void OnEnable() { LevelSession.Register(this); }
        void OnDisable() { LevelSession.Unregister(this); }

        void Update()
        {
            float dt = Time.deltaTime;
            age += dt;
            if (splashing)
            {
                Sprite s;
                bool playing = HazardUtil.Once(HazardUtil.Range(frames, 4, 3), Time.time - splashStart, splashFrameDuration, out s);
                if (s != null && spriteRenderer != null) spriteRenderer.sprite = s;
                if (!playing) Destroy(gameObject);
                return;
            }
            if (age >= lifeTime) { Destroy(gameObject); return; }

            velocity.y -= gravity * dt;
            Vector2 pos = transform.position;
            Vector2 move = velocity * dt;
            float dist = move.magnitude;
            if (dist > 0.0001f)
            {
                int mask = HazardUtil.SolidMask | GameLayers.MaskOf(GameLayers.Hazard);
                RaycastHit2D hit = Physics2D.CircleCast(pos, radius * 0.6f, move / dist, dist, mask);
                if (hit.collider != null)
                {
                    transform.position = hit.point + hit.normal * (radius * 0.4f);
                    Splash();
                    return;
                }
            }
            transform.position = pos + move;
            if (spriteRenderer != null)
            {
                Sprite s = HazardUtil.Loop(HazardUtil.Range(frames, 0, 4), age, frameDuration);
                if (s != null) spriteRenderer.sprite = s;
            }
        }

        void FixedUpdate()
        {
            if (splashing) return;
            PlayerDeathHandler p = HazardUtil.LivePlayer;
            if (p != null && HazardUtil.CircleHitsPlayer(transform.position, radius))
            {
                p.Die();
                Splash();
            }
        }

        void Splash()
        {
            if (splashing) return;
            splashing = true;
            splashStart = Time.time;
            GameAudio.PlayAt("slime_splash", transform.position, 0.8f);
            velocity = Vector2.zero;
        }

        public void ResetForRespawn()
        {
            Destroy(gameObject);
        }
    }
}
