using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

namespace PurrTales
{
    /// <summary>
    /// Final de Purr-tales (Sala 20). Al llegar con la Hechicera: ella agradece, lanza su hechizo sobre el gato,
    /// un destello lo convierte en HECHICERO (<see cref="SorcererForm"/>), se guarda el juego como terminado y aparece
    /// la tarjeta de FIN con las marcas y los créditos. Enter / Y regresa al menú principal.
    /// Mientras tanto se puede seguir caminando por la sala con la nueva forma.
    /// </summary>
    public class EndingSequence : MonoBehaviour
    {
        public SorceressNPC sorceress;
        public LevelGoal goal;
        [Tooltip("Hechicero.png recortado (14 cuadros).")]
        public Sprite[] sorcererSheet;
        public Sprite glowSprite;
        public Material spriteMaterial;
        public Rect roomRect;
        public int levelNumber = 3;
        public float triggerDistance = 2.6f;

        static readonly Color Gold = new Color(1f, 0.88f, 0.45f, 1f);
        static readonly Color Lavender = new Color(0.86f, 0.84f, 0.91f, 1f);
        static readonly Color Dim = new Color(0.62f, 0.56f, 0.72f, 1f);
        static readonly Color Pink = new Color(0.96f, 0.32f, 0.65f, 1f);
        static readonly Color Panel = new Color(0.067f, 0.02f, 0.137f, 0.86f);

        static readonly string[] Team =
        {
            "OSCAR EMILIANO ALVARADO AGUILAR",
            "GUSTAVO ANGEL CONTRERAS LOPEZ",
            "MIGUEL ANGEL SANCHEZ TAPIA",
            "ISAAC ESAU VELASQUEZ ONTIVEROS",
        };

        bool started;
        bool transformed;
        bool finished;
        bool leaving;
        float t;
        float flash;
        int gems, deaths;
        float seconds;
        PlayerDeathHandler player;
        SpriteRenderer aura;
        readonly List<SpriteRenderer> sparks = new List<SpriteRenderer>();
        SorcererForm form;

        void Start()
        {
            // la meta de esta sala la maneja el final (no regresa al mapa por su cuenta)
            if (goal != null)
            {
                goal.returnToMapOnComplete = false;
                Collider2D c = goal.GetComponent<Collider2D>();
                if (c != null) c.enabled = false;
            }
        }

        void Update()
        {
            if (!started)
            {
                PlayerDeathHandler p = HazardUtil.LivePlayer;
                if (p == null || sorceress == null) return;
                Vector2 d = (Vector2)p.transform.position - (Vector2)sorceress.transform.position;
                if (Mathf.Abs(d.x) <= triggerDistance && Mathf.Abs(d.y) <= 2.5f) Begin(p);
                return;
            }

            float dt = Time.deltaTime;
            float prev = t;
            t += dt;

            if (Passed(prev, 0.05f)) Toast("HECHICERA", "¡ME SALVASTE DEL VILLANO, GATITO!", 2.4f);
            if (Passed(prev, 2.7f)) Toast("HECHICERA", "TU VALOR MERECE UN DON... ¡RECÍBELO!", 2.4f);
            if (t >= 3.0f && t < 5.8f) UpdateMagic(t - 3.0f);
            if (Passed(prev, 5.6f)) TransformPlayer();
            if (t >= 4.8f && t < 5.6f) flash = Mathf.InverseLerp(4.8f, 5.6f, t);
            else if (t >= 5.6f) flash = Mathf.Clamp01(1f - (t - 5.6f) / 1.1f);
            if (Passed(prev, 6.4f)) Toast("¡AHORA ERES UN HECHICERO!", "EL GATO DOMINA LA MAGIA ARCANA", 3.6f);
            if (Passed(prev, 8.0f)) Finish();

            if (aura != null && t >= 5.6f)
            {
                Color c = aura.color;
                c.a = Mathf.Max(0f, c.a - dt * 0.5f);
                aura.color = c;
                if (c.a <= 0f) aura.enabled = false;
            }

            if (finished && !leaving && t > 10.5f && ConfirmPressed())
            {
                leaving = true;
                SceneFlow.ReturnToMainMenu();
            }
        }

        bool Passed(float prev, float at) { return prev < at && t >= at; }

        void Begin(PlayerDeathHandler p)
        {
            started = true;
            t = 0f;
            player = p;
            if (p.input != null) p.input.InputLocked = true;
            Rigidbody2D rb = p.GetComponent<Rigidbody2D>();
            if (rb != null) rb.linearVelocity = new Vector2(0f, Mathf.Min(0f, rb.linearVelocity.y));
            if (PortalManager.Instance != null) PortalManager.Instance.ClearAllPortals();
            if (sorceress != null) sorceress.BeginCasting();

            aura = NewSprite("Aura_Final", 30);
            aura.transform.SetParent(p.transform, false);
            aura.transform.localPosition = new Vector3(0f, 0.4f, 0f);
            aura.color = new Color(Gold.r, Gold.g, Gold.b, 0f);
            for (int i = 0; i < 10; i++)
            {
                SpriteRenderer s = NewSprite("Chispa_" + i, 31);
                s.transform.localScale = new Vector3(0.45f, 0.45f, 1f);
                s.enabled = false;
                sparks.Add(s);
            }
        }

        SpriteRenderer NewSprite(string n, int order)
        {
            var go = new GameObject(n);
            go.transform.SetParent(transform, false);
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = glowSprite;
            sr.sortingOrder = order;
            if (spriteMaterial != null) sr.sharedMaterial = spriteMaterial;
            return sr;
        }

        void UpdateMagic(float u)
        {
            if (player == null) return;
            Vector3 from = sorceress != null ? sorceress.transform.position + new Vector3(0f, 0.6f, 0f) : player.transform.position;
            Vector3 to = player.transform.position + new Vector3(0f, 0.4f, 0f);
            // chispas que viajan de la Hechicera al gato y luego giran a su alrededor
            for (int i = 0; i < sparks.Count; i++)
            {
                SpriteRenderer s = sparks[i];
                float k = Mathf.Clamp01((u - i * 0.12f) / 0.9f);
                s.enabled = u >= i * 0.12f;
                float ang = u * 6f + i * Mathf.PI * 2f / sparks.Count;
                Vector3 orbit = to + new Vector3(Mathf.Cos(ang), Mathf.Sin(ang) * 0.8f, 0f) * Mathf.Lerp(1.6f, 0.4f, Mathf.Clamp01(u / 2.6f));
                Vector3 arc = Vector3.Lerp(from, orbit, k) + new Vector3(0f, Mathf.Sin(k * Mathf.PI) * 1.2f, 0f);
                s.transform.position = arc;
                s.color = i % 2 == 0 ? Gold : new Color(0.8f, 0.55f, 1f, 1f);
            }
            if (aura != null)
            {
                float g = Mathf.Clamp01(u / 2.6f);
                float pulse = 1f + 0.08f * Mathf.Sin(u * 18f);
                aura.transform.localScale = new Vector3(1f + g * 5f, 1f + g * 5f, 1f) * pulse;
                aura.color = new Color(Gold.r, Gold.g, Gold.b, 0.25f + 0.55f * g);
            }
            if (u > 1.5f) HazardUtil.Shake(0.03f * (u - 1.5f), 0.1f);
        }

        void TransformPlayer()
        {
            if (transformed || player == null) return;
            transformed = true;
            for (int i = 0; i < sparks.Count; i++) if (sparks[i] != null) sparks[i].enabled = false;
            form = SorcererForm.Apply(player.gameObject, sorcererSheet);
            if (form != null) form.Cast(2.4f);
            HazardUtil.Shake(0.25f, 0.4f);
        }

        void Finish()
        {
            if (finished) return;
            finished = true;
            if (player != null && player.input != null) player.input.InputLocked = false;
            gems = LevelSession.Gems;
            deaths = player != null ? player.DeathCount : 0;
            seconds = Time.timeSinceLevelLoad;
            GameProgress.CompleteLevel(levelNumber, gems, deaths, seconds);
            GameProgress.GameCompleted = true;
        }

        static bool ConfirmPressed()
        {
            Keyboard kb = Keyboard.current;
            Gamepad gp = Gamepad.current;
            return (kb != null && (kb.enterKey.wasPressedThisFrame || kb.numpadEnterKey.wasPressedThisFrame))
                   || (gp != null && gp.buttonNorth.wasPressedThisFrame);
        }

        static void Toast(string main, string sub, float seconds)
        {
            if (LevelDirector.Instance != null && LevelDirector.Instance.hud != null)
                LevelDirector.Instance.hud.Toast(main, sub, seconds, true);
        }

        void OnGUI()
        {
            if (!started) return;
            Color prev = GUI.color;
            if (flash > 0.001f)
            {
                GUI.color = new Color(1f, 0.97f, 0.86f, flash);
                GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), Texture2D.whiteTexture);
                GUI.color = prev;
            }
            if (!finished || PauseMenu.Paused) return;

            LevelDirector dir = LevelDirector.Instance;
            LevelHUD hud = dir != null ? dir.hud : null;
            if (hud == null || hud.font == null) return;

            float a = Mathf.Clamp01((t - 8.4f) / 1.2f);
            if (a <= 0f) return;
            float s = Mathf.Max(1f, Mathf.Round(Screen.height / Mathf.Max(100f, hud.referenceHeight)));
            float cx = Screen.width * 0.5f;
            float w = 200f * s, h = 118f * s;
            Rect panel = new Rect(cx - w * 0.5f, 18f * s, w, h);
            GUI.color = new Color(Panel.r, Panel.g, Panel.b, Panel.a * a);
            GUI.DrawTexture(panel, Texture2D.whiteTexture);
            GUI.color = new Color(Gold.r, Gold.g, Gold.b, 0.8f * a);
            GUI.DrawTexture(new Rect(panel.x, panel.y, panel.width, s), Texture2D.whiteTexture);
            GUI.DrawTexture(new Rect(panel.x, panel.yMax - s, panel.width, s), Texture2D.whiteTexture);
            GUI.color = prev;

            float y = panel.y + 6f * s;
            hud.DrawText("FIN", cx, y, s * 3f, Fade(Gold, a), PixelTextAlign.Center);
            y += 24f * s;
            hud.DrawText("EL GATO RESCATÓ A LA HECHICERA", cx, y, s, Fade(Lavender, a), PixelTextAlign.Center);
            y += 9f * s;
            hud.DrawText("Y SE CONVIRTIÓ EN HECHICERO", cx, y, s, Fade(Lavender, a), PixelTextAlign.Center);
            y += 13f * s;
            string stats = "GEMAS " + gems + "/" + LevelSession.TotalGems + "   MUERTES " + deaths + "   TIEMPO " + GameProgress.FormatTime(seconds);
            hud.DrawText(stats, cx, y, s, Fade(Pink, a), PixelTextAlign.Center);
            y += 13f * s;
            hud.DrawText("DESARROLLO", cx, y, s, Fade(Dim, a), PixelTextAlign.Center);
            y += 9f * s;
            for (int i = 0; i < Team.Length; i++)
            {
                hud.DrawText(Team[i], cx, y, s, Fade(Lavender, a), PixelTextAlign.Center);
                y += 8f * s;
            }
            if (t > 10.5f && Mathf.Repeat(Time.unscaledTime * 1.5f, 1f) < 0.7f)
                hud.DrawText("ENTER / Y: VOLVER AL MENÚ", cx, panel.yMax + 4f * s, s, Fade(Gold, a), PixelTextAlign.Center);
        }

        static Color Fade(Color c, float a) { c.a *= a; return c; }
    }
}
