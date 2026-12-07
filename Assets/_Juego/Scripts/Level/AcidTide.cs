using UnityEngine;
using UnityEngine.Events;

namespace PurrTales
{
    /// <summary>
    /// Marea de ácido: la superficie sube, se desborda y vuelve a bajar.
    ///  · Modo Cycle: Reposo (bajo) → Aviso (burbujas aceleradas, superficie brillante, temblor leve) → Subida rápida →
    ///    Alto → Bajada lenta. El reloj arranca al entrar el jugador a la sala y se reinicia al reaparecer,
    ///    así cada intento empieza idéntico.
    ///  · Modo Chase: espera al jugador, avisa (<see cref="warnTime"/>) y sube sin parar a <see cref="chaseSpeed"/> u/s
    ///    hasta <see cref="highY"/>. Al reaparecer vuelve a su altura inicial y espera de nuevo.
    /// Mata al contacto como el ácido estático (hitbox al 85 % del alto de tile).
    /// Visual: la superficie usa el tile animado del ácido y el cuerpo es un volumen translúcido en degradado
    /// (<see cref="gradientBody"/>), así la marea se lee como líquido que sube sin tapar la sala con un patrón.
    /// El objeto se coloca en el borde izquierdo de la marea (transform.position.x); el ancho es <see cref="width"/>.
    /// </summary>
    [DisallowMultipleComponent]
    public class AcidTide : MonoBehaviour, ILevelResettable
    {
        public enum TideMode { Cycle, Chase }
        public enum TideState { Idle, Warning, Rising, Holding, Falling, Done }

        [Header("Modo")]
        public TideMode mode = TideMode.Cycle;
        [Tooltip("Si es verdadero, lowY/highY/floorY se miden desde transform.position.y; si no, son alturas de mundo.")]
        public bool relativeY = false;

        [Header("Geometría")]
        [Tooltip("Altura de la superficie en reposo (coincide con el ácido estático).")]
        public float lowY = 0f;
        [Tooltip("Altura máxima de la superficie.")]
        public float highY = 4f;
        [Tooltip("Fondo del pozo (el cuerpo de ácido se dibuja desde aquí).")]
        public float floorY = -4f;
        [Tooltip("Ancho en unidades a partir de transform.position.x.")]
        public float width = 8f;
        [Tooltip("Parte del tile que NO mata en la superficie (0.15 = hitbox al 85 %).")]
        public float surfaceMargin = 0.15f;
        [Tooltip("Oculta la marea mientras está en reposo (el ácido estático ya está dibujado ahí).")]
        public bool hideAtLow = true;

        [Header("Ciclo (Cycle)")]
        public float idleTime = 3f;
        public float warnTime = 1f;
        public float riseTime = 0.6f;
        public float holdTime = 2f;
        public float fallTime = 2.5f;
        [Tooltip("Adelanta el ciclo estos segundos (para encadenar mareas con ritmo distinto).")]
        public float startOffset = 0f;

        [Header("Persecución (Chase)")]
        [Tooltip("Velocidad de subida en unidades por segundo.")]
        public float chaseSpeed = 0.5f;
        [Tooltip("Segundos de espera tras entrar el jugador, antes del aviso.")]
        public float chaseDelay = 0.5f;

        [Header("Activación")]
        public RoomClock clock = new RoomClock();

        [Header("Visual")]
        public SpriteRenderer surfaceRenderer;
        public SpriteRenderer bodyRenderer;
        [Tooltip("Brillo que aparece sobre la superficie durante el aviso.")]
        public SpriteRenderer glow;
        [Tooltip("Tramos por columnas (x, ancho, base, techo) en mundo: el ácido solo se dibuja en el aire de la fosa, nunca encima del terreno.")]
        public Vector4[] runs;
        public SpriteRenderer[] runTops;
        public SpriteRenderer[] runBodies;
        public Sprite[] surfaceFrames;
        public Sprite[] bodyFrames;
        [Tooltip("N1_Acido_Alerta (si falta se usan los cuadros normales con el brillo).")]
        public Sprite[] warnFrames;
        public float frameDuration = 0.125f;
        public float warnFrameDuration = 0.07f;
        [Tooltip("Raíz de las burbujas (se mueve con la superficie).")]
        public Transform bubbleRoot;
        public RandomOneShotAnim[] bubbles;
        public Vector2 bubbleInterval = new Vector2(1.2f, 4f);
        public Vector2 warnBubbleInterval = new Vector2(0.1f, 0.35f);

        [Header("Cuerpo limpio")]
        [Tooltip("Dibuja el cuerpo de la marea como un volumen translúcido en degradado (se ve el fondo a través) en vez de "
                 + "repetir el tile de ácido en toda la altura, que tapaba la sala con un patrón pesado.")]
        public bool gradientBody = false;
        [Range(0f, 1f)] public float bodyOpacity = 0.78f;

        [Header("Aviso")]
        public float warnShakeAmplitude = 0.035f;

        [Header("Eventos (sonido / efectos)")]
        public UnityEvent onWarning;
        public UnityEvent onRise;
        public UnityEvent onHold;
        public UnityEvent onFall;

        public TideState State { get { return state; } }
        /// <summary>Altura actual de la superficie (mundo).</summary>
        public float SurfaceY { get { return surface; } }

        TideState state = TideState.Idle;
        float surface;
        float baseY;
        float chaseTimer;
        float nextShake;
        float animTimer;
        bool bubblesFast;
        bool hitActive;
        Rect hitRect;

        float Low { get { return relativeY ? baseY + lowY : lowY; } }
        float High { get { return relativeY ? baseY + highY : highY; } }
        float Floor { get { return relativeY ? baseY + floorY : floorY; } }

        void Awake()
        {
            baseY = transform.position.y;
            surface = Low;
            if (surfaceRenderer != null) HazardUtil.SetTiled(surfaceRenderer, surfaceRenderer.sprite, new Vector2(width, 1f));
            if (bodyRenderer != null)
            {
                if (gradientBody)
                {
                    bodyRenderer.sprite = GradientSprite();
                    bodyRenderer.drawMode = SpriteDrawMode.Sliced;
                    bodyRenderer.size = new Vector2(width, 1f);
                    bodyRenderer.color = new Color(1f, 1f, 1f, bodyOpacity);
                }
                else HazardUtil.SetTiled(bodyRenderer, bodyRenderer.sprite, new Vector2(width, 1f));
            }
            if (mode == TideMode.Chase)
                HazardRegistry.Register(this, "tide-chase", "EL ÁCIDO SUBE", "NO PARA DE SUBIR - SIGUE ESCALANDO, NO TE DETENGAS");
            else
                HazardRegistry.Register(this, "tide", "MAREA DE ÁCIDO", "LAS BURBUJAS Y EL BRILLO AVISAN - ESPERA EN TERRENO ALTO");
            Apply();
        }

        void OnEnable() { LevelSession.Register(this); }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            HazardRegistry.Unregister(this);
        }

        public void ResetForRespawn()
        {
            clock.Reset();
            state = TideState.Idle;
            surface = Low;
            chaseTimer = 0f;
            bubblesFast = false;
            Apply();
        }

        float CycleLength { get { return Mathf.Max(0.1f, idleTime + warnTime + riseTime + holdTime + fallTime); } }

        void Update()
        {
            float dt = Time.deltaTime;
            if (clock.Tick(dt))
            {
                if (mode == TideMode.Cycle) UpdateCycle();
                else UpdateChase(dt);
            }
            Apply();
        }

        void SetState(TideState next)
        {
            if (state == next) return;
            state = next;
            switch (next)
            {
                case TideState.Warning: if (onWarning != null) onWarning.Invoke(); GameAudio.Play("tide_warn"); break;
                case TideState.Rising: if (onRise != null) onRise.Invoke(); GameAudio.Play("tide_rise"); break;
                case TideState.Holding: if (onHold != null) onHold.Invoke(); break;
                case TideState.Falling: if (onFall != null) onFall.Invoke(); break;
            }
        }

        void UpdateCycle()
        {
            float t = Mathf.Repeat(clock.Elapsed + startOffset, CycleLength);
            float low = Low, high = High;
            if (t < idleTime)
            {
                SetState(TideState.Idle);
                surface = low;
                return;
            }
            t -= idleTime;
            if (t < warnTime)
            {
                SetState(TideState.Warning);
                surface = low;
                return;
            }
            t -= warnTime;
            if (t < riseTime)
            {
                SetState(TideState.Rising);
                float u = riseTime > 0f ? t / riseTime : 1f;
                surface = Mathf.Lerp(low, high, 1f - (1f - u) * (1f - u));   // sale disparada y se frena arriba
                return;
            }
            t -= riseTime;
            if (t < holdTime)
            {
                SetState(TideState.Holding);
                surface = high + Mathf.Sin(Time.time * 6f) * 0.03f;
                return;
            }
            t -= holdTime;
            SetState(TideState.Falling);
            float f = fallTime > 0f ? Mathf.Clamp01(t / fallTime) : 1f;
            surface = Mathf.Lerp(high, low, f * f * (3f - 2f * f));       // baja lenta y suave
        }

        void UpdateChase(float dt)
        {
            if (state == TideState.Done) return;
            chaseTimer += dt;
            if (chaseTimer < chaseDelay)
            {
                SetState(TideState.Idle);
                surface = Low;
                return;
            }
            if (chaseTimer < chaseDelay + warnTime)
            {
                SetState(TideState.Warning);
                surface = Low;
                return;
            }
            SetState(TideState.Rising);
            surface = Mathf.MoveTowards(surface, High, chaseSpeed * dt);
            if (surface >= High - 0.0001f) SetState(TideState.Done);
        }

        void Apply()
        {
            float low = Low;
            bool warning = state == TideState.Warning;
            bool risen = surface > low + 0.01f;
            bool visible = !hideAtLow || risen || warning;
            float floor = Floor;
            float surfPx = Mathf.Round(surface * 16f) / 16f;

            // Colisión (el ácido estático ya mata en reposo): solo mientras está elevada.
            hitActive = risen;
            if (hitActive)
            {
                float top = surface - surfaceMargin - 0.06f;
                hitRect = new Rect(transform.position.x + 0.06f, floor, width - 0.12f, Mathf.Max(0.01f, top - floor));
            }

            // Animación.
            animTimer += Time.deltaTime;
            Sprite[] top0 = warning && warnFrames != null && warnFrames.Length > 0 ? warnFrames : surfaceFrames;
            float topDur = warning && warnFrames != null && warnFrames.Length > 0 ? warnFrameDuration : (warning ? frameDuration * 0.5f : frameDuration);
            Sprite topSprite = HazardUtil.Loop(top0, animTimer, topDur);
            Sprite bodySprite = HazardUtil.Loop(bodyFrames, animTimer, frameDuration);

            if (runs != null && runs.Length > 0 && runTops != null && runBodies != null)
            {
                // Tramos por columna con los mismos tiles del ácido original: la marea sube pareja y no tapa pilares.
                for (int i = 0; i < runs.Length && i < runTops.Length && i < runBodies.Length; i++)
                {
                    Vector4 rn = runs[i];
                    float x = rn.x, w = rn.y, bottom = rn.z, ceil = rn.w;
                    float s = Mathf.Min(surfPx, ceil);
                    float h = s - bottom;
                    SpriteRenderer rt = runTops[i], rb = runBodies[i];
                    bool on = visible && h > 0.01f;
                    if (rt != null)
                    {
                        rt.enabled = on;
                        if (on)
                        {
                            float th = Mathf.Min(1f, h);
                            HazardUtil.SetTiled(rt, topSprite != null ? topSprite : rt.sprite, new Vector2(w, th));
                            rt.transform.position = new Vector3(x + w * 0.5f, s - th * 0.5f, transform.position.z);
                        }
                    }
                    if (rb != null)
                    {
                        float bh = h - 1f;
                        rb.enabled = on && bh > 0.01f;
                        if (rb.enabled)
                        {
                            HazardUtil.SetTiled(rb, bodySprite != null ? bodySprite : rb.sprite, new Vector2(w, bh));
                            rb.transform.position = new Vector3(x + w * 0.5f, bottom + bh * 0.5f, transform.position.z);
                        }
                    }
                }
                if (surfaceRenderer != null) surfaceRenderer.enabled = false;
                if (bodyRenderer != null) bodyRenderer.enabled = false;
            }
            else if (surfaceRenderer != null)
            {
                surfaceRenderer.enabled = visible;
                if (visible)
                {
                    HazardUtil.SetTiled(surfaceRenderer, topSprite != null ? topSprite : surfaceRenderer.sprite, new Vector2(width, 1f));
                    surfaceRenderer.transform.position = new Vector3(transform.position.x + width * 0.5f, surfPx - 0.5f, transform.position.z);
                }
            }
            if (bodyRenderer != null && (runs == null || runs.Length == 0))
            {
                float bodyTop = surfPx - 1f;
                float h = bodyTop - floor;
                bodyRenderer.enabled = visible && h > 0.01f;
                if (bodyRenderer.enabled)
                {
                    if (gradientBody)
                    {
                        bodyRenderer.size = new Vector2(width, h);
                        // al subir, el volumen se aclara un poco (se ve "fresco"); quieto, vuelve a su opacidad
                        float a = state == TideState.Rising ? Mathf.Min(1f, bodyOpacity + 0.08f) : bodyOpacity;
                        bodyRenderer.color = new Color(1f, 1f, 1f, a);
                    }
                    else HazardUtil.SetTiled(bodyRenderer, bodySprite != null ? bodySprite : bodyRenderer.sprite, new Vector2(width, h));
                    bodyRenderer.transform.position = new Vector3(transform.position.x + width * 0.5f, floor + h * 0.5f, transform.position.z);
                }
            }
            if (glow != null)
            {
                // el brillo solo avisa (y acompaña la subida); arriba y bajando ya no tapa la sala
                glow.enabled = warning || state == TideState.Rising;
                Color c = glow.color;
                c.a = warning ? 0.28f + 0.14f * Mathf.Sin(Time.time * 18f) : 0.16f;
                glow.color = c;
                glow.transform.position = new Vector3(transform.position.x + width * 0.5f, surfPx + 0.2f, transform.position.z);
                glow.transform.localScale = new Vector3(width + 0.5f, 1.2f, 1f);
            }

            // Burbujas: más rápidas durante el aviso.
            if (bubbleRoot != null)
            {
                if (bubbleRoot.gameObject.activeSelf != visible) bubbleRoot.gameObject.SetActive(visible);
                bubbleRoot.position = new Vector3(bubbleRoot.position.x, surfPx - 1f, bubbleRoot.position.z);
            }
            if (bubbles != null && bubblesFast != warning)
            {
                bubblesFast = warning;
                for (int i = 0; i < bubbles.Length; i++)
                    if (bubbles[i] != null) bubbles[i].interval = warning ? warnBubbleInterval : bubbleInterval;
            }

            // Temblor leve de cámara durante el aviso.
            if (warning && clock.Running && Time.time >= nextShake)
            {
                nextShake = Time.time + 0.2f;
                HazardUtil.Shake(warnShakeAmplitude, 0.22f);
            }
        }

        // ------------------------------------------------------------------ volumen en degradado
        static Sprite gradient;

        /// <summary>
        /// Sprite de 4 × 32 px (16 px por unidad) con bandas de la paleta: línea de espuma, verde vivo y verde profundo.
        /// Se dibuja en modo Sliced con borde superior de 10 px, así la espuma y la franja clara miden siempre lo mismo
        /// y solo el fondo oscuro se estira con la altura de la marea.
        /// </summary>
        static Sprite GradientSprite()
        {
            if (gradient != null) return gradient;
            const int W = 4, H = 32;
            var tex = new Texture2D(W, H, TextureFormat.RGBA32, false);
            tex.filterMode = FilterMode.Point;
            tex.wrapMode = TextureWrapMode.Clamp;
            Color foam = Hex(0x9BE36B, 0.95f), bright = Hex(0x3FA34D, 0.80f), mid = Hex(0x1F5A35, 0.86f), deep = Hex(0x12301F, 0.92f);
            for (int y = 0; y < H; y++)
            {
                int fromTop = H - 1 - y;
                Color col = fromTop < 1 ? foam : fromTop < 4 ? bright : fromTop < 10 ? mid : deep;
                // tramado de 2 px entre bandas para que no se vea un corte duro
                for (int x = 0; x < W; x++)
                {
                    Color cc = col;
                    if ((fromTop == 4 || fromTop == 10) && ((x + y) & 1) == 0) cc = fromTop == 4 ? bright : mid;
                    tex.SetPixel(x, y, cc);
                }
            }
            tex.Apply(false, true);
            gradient = Sprite.Create(tex, new Rect(0, 0, W, H), new Vector2(0.5f, 0.5f), 16f, 0, SpriteMeshType.FullRect,
                                     new Vector4(0f, 0f, 0f, 10f));
            gradient.name = "Marea_Degradado";
            return gradient;
        }

        static Color Hex(int rgb, float a)
        {
            return new Color(((rgb >> 16) & 255) / 255f, ((rgb >> 8) & 255) / 255f, (rgb & 255) / 255f, a);
        }

        void FixedUpdate()
        {
            if (!hitActive) return;
            PlayerDeathHandler p = HazardUtil.LivePlayer;
            if (p == null) return;
            if (HazardUtil.RectHitsPlayer(hitRect, 0f)) p.Die();
        }

        void OnDrawGizmosSelected()
        {
            float bx = transform.position.x;
            float by = relativeY ? transform.position.y : 0f;
            Gizmos.color = new Color(0.4f, 1f, 0.3f, 0.7f);
            Gizmos.DrawLine(new Vector3(bx, by + lowY, 0f), new Vector3(bx + width, by + lowY, 0f));
            Gizmos.color = new Color(1f, 0.4f, 0.3f, 0.7f);
            Gizmos.DrawLine(new Vector3(bx, by + highY, 0f), new Vector3(bx + width, by + highY, 0f));
        }
    }
}
