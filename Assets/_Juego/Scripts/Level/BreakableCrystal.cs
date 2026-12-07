using UnityEngine;
using UnityEngine.Events;

namespace PurrTales
{
    /// <summary>
    /// Bloque de cristal sólido (capa Ground) que se rompe cuando el jugador lo ATRAVIESA con un DASH dirigido hacia él.
    /// Al romperse recarga el dash. Solo regresa cuando el jugador reaparece.
    /// Cuadros (N1_Cristal_Rompible): 0-3 brillo en reposo, 4-9 rotura.
    /// </summary>
    [RequireComponent(typeof(BoxCollider2D))]
    public class BreakableCrystal : MonoBehaviour, ILevelResettable
    {
        public SpriteRenderer spriteRenderer;
        public Sprite[] idleFrames;
        public Sprite[] shatterFrames;
        public float idleFrameDuration = 0.18f;
        public float shatterFrameDuration = 0.05f;
        [Tooltip("Margen alrededor del bloque donde se detecta el dash (el dash avanza ~0.4 u por cuadro de física).")]
        public float senseMargin = 0.35f;
        [Tooltip("Qué tan alineado debe ir el dash hacia el bloque (1 = de frente, 0 = de lado).")]
        [Range(0f, 1f)] public float minAlignment = 0.35f;
        public UnityEvent onShatter;

        public bool Broken { get { return broken; } }

        BoxCollider2D col;
        bool broken;
        float shatterTime;
        float animOffset;

        void Awake()
        {
            col = GetComponent<BoxCollider2D>();
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
            animOffset = Random.value * 4f;
            HazardRegistry.Register(this, "crystal-wall", "CRISTAL FRÁGIL", "ATRAVIÉSALO CON DASH PARA ROMPERLO Y RECUPERAR EL DASH");
        }

        void OnEnable() { LevelSession.Register(this); }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            HazardRegistry.Unregister(this);
        }

        void Update()
        {
            if (spriteRenderer == null) return;
            if (!broken)
            {
                Sprite s = HazardUtil.Loop(idleFrames, Time.time + animOffset, idleFrameDuration);
                if (s != null) spriteRenderer.sprite = s;
            }
            else if (spriteRenderer.enabled)
            {
                Sprite s;
                bool playing = HazardUtil.Once(shatterFrames, Time.time - shatterTime, shatterFrameDuration, out s);
                if (s != null) spriteRenderer.sprite = s;
                if (!playing) spriteRenderer.enabled = false;
            }
        }

        void FixedUpdate()
        {
            if (broken) return;
            PlayerDeathHandler p = HazardUtil.LivePlayer;
            if (p == null || !HazardUtil.IsDashing(p)) return;
            Bounds me = col.bounds;
            Bounds pb;
            if (!HazardUtil.TryPlayerBounds(out pb)) return;

            me.Expand(senseMargin * 2f);
            if (!me.Intersects(pb)) return;

            Vector2 toBlock = (Vector2)col.bounds.center - (Vector2)pb.center;
            Vector2 dir = p.dash.DashDirection;
            if (toBlock.sqrMagnitude < 0.0001f || Vector2.Dot(dir.normalized, toBlock.normalized) < minAlignment) return;
            Shatter(p);
        }

        void Shatter(PlayerDeathHandler player)
        {
            broken = true;
            col.enabled = false;
            shatterTime = Time.time;
            if (onShatter != null) onShatter.Invoke();
            GameAudio.PlayAt("crystal_break", transform.position);
            HazardUtil.DashRefill(player, transform.position);
        }

        public void ResetForRespawn()
        {
            broken = false;
            col.enabled = true;
            if (spriteRenderer != null)
            {
                spriteRenderer.enabled = true;
                if (idleFrames != null && idleFrames.Length > 0) spriteRenderer.sprite = idleFrames[0];
            }
        }
    }
}
