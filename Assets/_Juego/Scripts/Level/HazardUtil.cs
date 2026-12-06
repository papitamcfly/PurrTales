using System;
using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Utilidades compartidas por los peligros y enemigos del nivel (marea de ácido, estalactitas, arañas...):
    /// acceso al jugador, comprobaciones de solapamiento, sacudida de cámara y ayudas de sprites.
    /// </summary>
    public static class HazardUtil
    {
        static Collider2D cachedCollider;
        static PlayerDeathHandler cachedOwner;

        /// <summary>Capas sólidas (suelo, pared, superficie de portal y madera de un sentido).</summary>
        public static LayerMask SolidMask
        {
            get { return GameLayers.MaskOf(GameLayers.Ground, GameLayers.Wall, GameLayers.PortalSurface, GameLayers.OneWay); }
        }

        /// <summary>Capas macizas sin madera de un sentido (para criaturas que reptan).</summary>
        public static LayerMask CrawlMask
        {
            get { return GameLayers.MaskOf(GameLayers.Ground, GameLayers.Wall, GameLayers.PortalSurface); }
        }

        public static PlayerDeathHandler Player
        {
            get { return LevelDirector.Instance != null ? LevelDirector.Instance.player : null; }
        }

        /// <summary>Jugador vivo y activo (null si no existe o está muerto).</summary>
        public static PlayerDeathHandler LivePlayer
        {
            get
            {
                PlayerDeathHandler p = Player;
                return p != null && !p.IsDead ? p : null;
            }
        }

        /// <summary>Jugador dueño del collider (solo si está vivo).</summary>
        public static PlayerDeathHandler FromCollider(Collider2D other)
        {
            if (other == null) return null;
            Rigidbody2D body = other.attachedRigidbody;
            if (body == null) return null;
            PlayerDeathHandler p = body.GetComponent<PlayerDeathHandler>();
            return p != null && !p.IsDead ? p : null;
        }

        public static bool IsDashing(PlayerDeathHandler p)
        {
            return p != null && p.dash != null && p.dash.IsDashing;
        }

        /// <summary>Recarga el dash del jugador y da el feedback de golpe (temblor + congelado cortito).</summary>
        public static void DashRefill(PlayerDeathHandler p, Vector3 at)
        {
            if (p != null && p.dash != null) p.dash.RechargeDash(true);
            if (LevelDirector.Instance != null) LevelDirector.Instance.OnEnemyDefeated(at);
        }

        public static bool TryPlayerBounds(out Bounds bounds)
        {
            PlayerDeathHandler p = LivePlayer;
            bounds = new Bounds();
            if (p == null) return false;
            if (cachedOwner != p || cachedCollider == null)
            {
                cachedOwner = p;
                cachedCollider = p.movement != null && p.movement.bodyCollider != null
                    ? p.movement.bodyCollider : p.GetComponent<Collider2D>();
            }
            if (cachedCollider == null) return false;
            bounds = cachedCollider.bounds;
            return true;
        }

        public static bool TryPlayerPosition(out Vector2 pos)
        {
            Bounds b;
            if (TryPlayerBounds(out b)) { pos = b.center; return true; }
            pos = Vector2.zero;
            return false;
        }

        /// <summary>El jugador está dentro del rectángulo (un rectángulo vacío cuenta como "siempre").</summary>
        public static bool PlayerInRect(Rect r)
        {
            if (r.width <= 0f || r.height <= 0f) return true;
            Vector2 p;
            return TryPlayerPosition(out p) && r.Contains(p);
        }

        /// <summary>El cuerpo del jugador toca el rectángulo (se encoge <paramref name="shrink"/> por lado).</summary>
        public static bool RectHitsPlayer(Rect r, float shrink)
        {
            Bounds b;
            if (!TryPlayerBounds(out b)) return false;
            float x0 = b.min.x + shrink, x1 = b.max.x - shrink, y0 = b.min.y + shrink, y1 = b.max.y - shrink;
            return x1 > r.xMin && x0 < r.xMax && y1 > r.yMin && y0 < r.yMax;
        }

        /// <summary>El cuerpo del jugador toca el círculo.</summary>
        public static bool CircleHitsPlayer(Vector2 center, float radius)
        {
            Bounds b;
            if (!TryPlayerBounds(out b)) return false;
            float nx = Mathf.Clamp(center.x, b.min.x, b.max.x);
            float ny = Mathf.Clamp(center.y, b.min.y, b.max.y);
            return (nx - center.x) * (nx - center.x) + (ny - center.y) * (ny - center.y) <= radius * radius;
        }

        public static void Shake(float amplitude, float duration)
        {
            LevelDirector d = LevelDirector.Instance;
            if (d != null && d.roomCamera != null) d.roomCamera.Shake(amplitude, duration);
        }

        /// <summary>Agrega (si falta) un Rigidbody2D cinemático para que los triggers de objetos móviles sean fiables.</summary>
        public static Rigidbody2D EnsureKinematic(GameObject go)
        {
            Rigidbody2D rb = go.GetComponent<Rigidbody2D>();
            if (rb == null) rb = go.AddComponent<Rigidbody2D>();
            rb.bodyType = RigidbodyType2D.Kinematic;
            rb.gravityScale = 0f;
            return rb;
        }

        /// <summary>Cuadro de una animación en bucle (null si no hay cuadros).</summary>
        public static Sprite Loop(Sprite[] frames, float time, float frameDuration)
        {
            if (frames == null || frames.Length == 0) return null;
            int i = frameDuration > 0f ? Mathf.FloorToInt(time / frameDuration) : 0;
            return frames[((i % frames.Length) + frames.Length) % frames.Length];
        }

        /// <summary>Cuadro de una animación de una sola pasada; devuelve false cuando ya terminó.</summary>
        public static bool Once(Sprite[] frames, float time, float frameDuration, out Sprite sprite)
        {
            sprite = null;
            if (frames == null || frames.Length == 0) return false;
            int i = Mathf.FloorToInt(time / Mathf.Max(0.001f, frameDuration));
            if (i >= frames.Length) { sprite = frames[frames.Length - 1]; return false; }
            sprite = frames[Mathf.Max(0, i)];
            return true;
        }

        /// <summary>Subarreglo de cuadros [from, from+count) (recorta si el arreglo es más corto).</summary>
        public static Sprite[] Range(Sprite[] src, int from, int count)
        {
            if (src == null || src.Length == 0) return new Sprite[0];
            from = Mathf.Clamp(from, 0, src.Length - 1);
            count = Mathf.Clamp(count, 1, src.Length - from);
            Sprite[] o = new Sprite[count];
            Array.Copy(src, from, o, 0, count);
            return o;
        }

        /// <summary>Sprite en modo mosaico con el tamaño dado (se vuelve a fijar el tamaño porque cambiar de sprite lo reinicia).</summary>
        public static void SetTiled(SpriteRenderer sr, Sprite sprite, Vector2 size)
        {
            if (sr == null) return;
            sr.drawMode = SpriteDrawMode.Tiled;
            sr.tileMode = SpriteTileMode.Continuous;
            if (sprite != null && sr.sprite != sprite) sr.sprite = sprite;
            sr.size = size;
        }
    }

    /// <summary>
    /// Reloj de sala: arranca cuando el jugador entra en el rectángulo y se reinicia al reaparecer.
    /// Así cada intento empieza idéntico (justicia estilo Celeste).
    /// </summary>
    [Serializable]
    public class RoomClock
    {
        [Tooltip("Zona (mundo) que activa el reloj al entrar el jugador. Vacía = siempre activo.")]
        public Rect activeRect;

        float elapsed;
        bool running;

        public bool Running { get { return running; } }
        public float Elapsed { get { return elapsed; } }

        public void Reset()
        {
            elapsed = 0f;
            running = false;
        }

        /// <summary>Avanza el reloj; devuelve true si está corriendo.</summary>
        public bool Tick(float dt)
        {
            if (!running)
            {
                if (!HazardUtil.PlayerInRect(activeRect)) return false;
                running = true;
            }
            elapsed += dt;
            return true;
        }
    }

    /// <summary>
    /// Registro de avisos de primer encuentro para los peligros nuevos; LevelDirector lo consulta al entrar a una sala.
    /// </summary>
    public static class HazardRegistry
    {
        class Entry
        {
            public Component owner;
            public string key, title, body;
        }

        static readonly List<Entry> entries = new List<Entry>();

        public static void Register(Component owner, string key, string title, string body)
        {
            for (int i = 0; i < entries.Count; i++) if (entries[i].owner == owner) return;
            entries.Add(new Entry { owner = owner, key = key, title = title, body = body });
        }

        public static void Unregister(Component owner)
        {
            for (int i = entries.Count - 1; i >= 0; i--) if (entries[i].owner == owner) entries.RemoveAt(i);
        }

        /// <summary>Primer aviso aún no mostrado de un peligro dentro de la sala.</summary>
        public static bool TryGetHint(RoomZone room, HashSet<string> shown, out string key, out string title, out string body)
        {
            for (int i = 0; i < entries.Count; i++)
            {
                Entry e = entries[i];
                if (e.owner == null || shown.Contains(e.key)) continue;
                if (!room.Contains(e.owner.transform.position)) continue;
                key = e.key; title = e.title; body = e.body;
                return true;
            }
            key = title = body = null;
            return false;
        }
    }
}
