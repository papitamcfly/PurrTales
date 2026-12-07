using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Jefe Final de Purr-tales (El Villano, Sala 19 - Salón del Trono).
    /// Combate de 3 fases (HP = 3 -> 2 -> 1 -> 0) usando las posiciones de <see cref="phasePositions"/>:
    ///  - Tocarlo sin Dash mata al jugador.
    ///  - Atravesarlo con Dash le inflige 1 golpe, recarga el dash del jugador, activa 0.50 s de invulnerabilidad,
    ///    reproduce Dano (12-14) + Casteo_Portal (6-11) y se teletransporta a la siguiente fase (reviviendo los cráneos K).
    ///  - Al caer a 0 HP reproduce Derrota (15-20), desactiva los peligros de la arena, abre BossGate y avisa a la Hechicera.
    ///  - Si el jugador muere en la Sala 19, todo vuelve a Fase 1 (HP = 3) y BossGate se cierra.
    /// </summary>
    [RequireComponent(typeof(CircleCollider2D))]
    public class VillainBoss : MonoBehaviour, ILevelResettable
    {
        enum BossState { Idle, Damaged, Teleporting, Defeated }

        [Header("Visuales (Villano.png, 21 cuadros 32x32)")]
        public SpriteRenderer spriteRenderer;
        [Tooltip("Idle_Flotando (0-5).")]
        public Sprite[] idleFrames;
        [Tooltip("Casteo_Portal (6-11).")]
        public Sprite[] castFrames;
        [Tooltip("Dano (12-14).")]
        public Sprite[] damageFrames;
        [Tooltip("Derrota (15-20).")]
        public Sprite[] defeatFrames;
        public SpriteRenderer glow;
        [Tooltip("Sellos arcanos de vida sobre el Villano (3).")]
        public SpriteRenderer[] sealRenderers;

        [Header("Fases y Arena (Sala 19)")]
        public Vector2[] phasePositions;
        public Rect arenaBounds;
        public BossGate bossGate;
        public DarkOrb[] arenaOrbs;
        public EnergyConduit[] arenaConduits;
        public FloatingSkull[] arenaSkulls;
        public SorceressNPC captiveSorceress;

        [Header("Tiempos")]
        public float invulnDuration = 0.50f;
        public float damageDuration = 0.26f;
        public float castDuration = 0.42f;
        public float idleFrameDuration = 0.11f;
        public float defeatFrameDuration = 0.11f;
        public float hoverAmplitude = 0.15f;
        public float hoverSpeed = 2.2f;

        static readonly Color SealActive = new Color(0.96f, 0.32f, 0.65f, 1f);
        static readonly Color SealSpent = new Color(0.28f, 0.16f, 0.36f, 0.35f);
        static readonly Color BarBg = new Color(0.067f, 0.02f, 0.137f, 0.82f);
        static readonly Color BarGold = new Color(1f, 0.945f, 0.659f, 1f);

        CircleCollider2D col;
        BossState state = BossState.Idle;
        int maxHp = 3;
        int hp = 3;
        int phaseIndex;
        float stateTimer;
        float animTimer;
        float invulnUntil = -99f;
        bool teleportMoved;
        Vector3 anchorPos;
        Transform playerT;

        public int HP { get { return hp; } }
        public int MaxHP { get { return maxHp; } }
        public int PhaseIndex { get { return phaseIndex; } }
        public bool IsDefeated { get { return state == BossState.Defeated; } }

        void Awake()
        {
            col = GetComponent<CircleCollider2D>();
            col.isTrigger = true;
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
            maxHp = phasePositions != null && phasePositions.Length > 0 ? phasePositions.Length : 3;
            ResetEncounterState();
            HazardRegistry.Register(this, "villain-boss", "EL VILLANO", "ATRAVIÉSALO CON DASH TRAS PORTALES (3 GOLPES)");
        }

        void OnEnable()
        {
            LevelSession.Register(this);
        }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            HazardRegistry.Unregister(this);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            animTimer += dt;
            stateTimer += dt;

            if (playerT == null && LevelDirector.Instance != null && LevelDirector.Instance.player != null)
                playerT = LevelDirector.Instance.player.transform;

            switch (state)
            {
                case BossState.Idle:
                {
                    float bob = Mathf.Sin(Time.time * hoverSpeed) * hoverAmplitude;
                    transform.position = anchorPos + new Vector3(0f, bob, 0f);
                    if (spriteRenderer != null)
                    {
                        Sprite sp = HazardUtil.Loop(idleFrames, animTimer, idleFrameDuration);
                        if (sp != null) spriteRenderer.sprite = sp;
                        spriteRenderer.color = Color.white;
                        if (playerT != null) spriteRenderer.flipX = playerT.position.x > transform.position.x;
                    }
                    break;
                }
                case BossState.Damaged:
                {
                    float shake = 0.08f * (1f - Mathf.Clamp01(stateTimer / Mathf.Max(0.01f, damageDuration)));
                    transform.position = anchorPos + new Vector3(Random.Range(-shake, shake), Random.Range(-shake, shake), 0f);
                    if (spriteRenderer != null)
                    {
                        Sprite sp = HazardUtil.Loop(damageFrames, stateTimer, 0.07f);
                        if (sp != null) spriteRenderer.sprite = sp;
                        bool flash = Mathf.Repeat(Time.time * 24f, 1f) < 0.5f;
                        spriteRenderer.color = flash ? new Color(1f, 0.65f, 0.85f, 1f) : Color.white;
                    }
                    if (stateTimer >= damageDuration)
                    {
                        state = BossState.Teleporting;
                        stateTimer = 0f;
                        teleportMoved = false;
                    }
                    break;
                }
                case BossState.Teleporting:
                {
                    float half = castDuration * 0.5f;
                    if (!teleportMoved && stateTimer >= half)
                    {
                        teleportMoved = true;
                        MoveToPhase(phaseIndex);
                        ReviveArenaSkulls();
                    }
                    if (spriteRenderer != null)
                    {
                        Sprite sp = HazardUtil.Loop(castFrames, stateTimer, castDuration / Mathf.Max(1, castFrames != null ? castFrames.Length : 6));
                        if (sp != null) spriteRenderer.sprite = sp;
                        float distFromMid = Mathf.Abs(stateTimer - half) / Mathf.Max(0.01f, half);
                        spriteRenderer.color = new Color(0.88f, 0.68f, 1f, Mathf.Clamp01(0.25f + 0.75f * distFromMid));
                    }
                    if (stateTimer >= castDuration)
                    {
                        state = BossState.Idle;
                        stateTimer = 0f;
                        if (spriteRenderer != null) spriteRenderer.color = Color.white;
                    }
                    break;
                }
                case BossState.Defeated:
                {
                    if (spriteRenderer != null && spriteRenderer.enabled)
                    {
                        Sprite sp;
                        if (HazardUtil.Once(defeatFrames, stateTimer, defeatFrameDuration, out sp))
                        {
                            if (sp != null) spriteRenderer.sprite = sp;
                        }
                        else
                        {
                            spriteRenderer.enabled = false;
                        }
                    }
                    break;
                }
            }
        }

        void OnTriggerEnter2D(Collider2D other) { Touch(other); }
        void OnTriggerStay2D(Collider2D other) { Touch(other); }

        void Touch(Collider2D other)
        {
            if (state == BossState.Defeated) return;
            if (Time.time < invulnUntil) return;

            PlayerDeathHandler p = HazardUtil.FromCollider(other);
            if (p == null) return;

            if (HazardUtil.IsDashing(p))
            {
                TakeHit(p);
            }
            else if (state == BossState.Idle)
            {
                p.Die();
            }
        }

        void TakeHit(PlayerDeathHandler p)
        {
            hp = Mathf.Max(0, hp - 1);
            invulnUntil = Time.time + invulnDuration;
            UpdateSeals();

            HazardUtil.DashRefill(p, transform.position);
            HazardUtil.Shake(0.24f, 0.25f);

            if (hp <= 0)
            {
                DefeatBoss();
                return;
            }

            phaseIndex = Mathf.Clamp(maxHp - hp, 0, phasePositions != null ? phasePositions.Length - 1 : 0);
            state = BossState.Damaged;
            stateTimer = 0f;

            if (LevelDirector.Instance != null && LevelDirector.Instance.hud != null)
            {
                if (hp == 1)
                    LevelDirector.Instance.hud.Toast("¡FASE FINAL!", "UN GOLPE MÁS PARA DERROTARLO", 2.3f, true);
                else
                    LevelDirector.Instance.hud.Toast("¡FASE " + (phaseIndex + 1) + "!", "EL VILLANO CAMBIA DE POSICIÓN", 2.2f, true);
            }
        }

        void DefeatBoss()
        {
            state = BossState.Defeated;
            stateTimer = 0f;
            if (col != null) col.enabled = false;
            if (glow != null) glow.enabled = false;
            UpdateSeals();
            SetArenaHazardsSuppressed(true);

            if (bossGate != null) bossGate.Open();
            if (captiveSorceress != null) captiveSorceress.OnBossDefeated();

            if (LevelDirector.Instance != null && LevelDirector.Instance.hud != null)
                LevelDirector.Instance.hud.Toast("¡VILLANO DERROTADO!", "RESCATA A LA HECHICERA", 4.5f, true);
        }

        void MoveToPhase(int index)
        {
            if (phasePositions != null && index >= 0 && index < phasePositions.Length)
                anchorPos = new Vector3(phasePositions[index].x, phasePositions[index].y, transform.position.z);
            else
                anchorPos = transform.position;
            transform.position = anchorPos;
        }

        void ReviveArenaSkulls()
        {
            if (arenaSkulls == null) return;
            for (int i = 0; i < arenaSkulls.Length; i++)
                if (arenaSkulls[i] != null) arenaSkulls[i].Revive();
        }

        void SetArenaHazardsSuppressed(bool suppressed)
        {
            if (arenaOrbs != null)
                for (int i = 0; i < arenaOrbs.Length; i++)
                    if (arenaOrbs[i] != null) arenaOrbs[i].SetSuppressed(suppressed);

            if (arenaConduits != null)
                for (int i = 0; i < arenaConduits.Length; i++)
                    if (arenaConduits[i] != null) arenaConduits[i].SetSuppressed(suppressed);

            if (arenaSkulls != null)
                for (int i = 0; i < arenaSkulls.Length; i++)
                    if (arenaSkulls[i] != null) arenaSkulls[i].SetSuppressed(suppressed);
        }

        void UpdateSeals()
        {
            if (sealRenderers == null) return;
            bool show = state != BossState.Defeated;
            for (int i = 0; i < sealRenderers.Length; i++)
            {
                SpriteRenderer sr = sealRenderers[i];
                if (sr == null) continue;
                sr.enabled = show;
                sr.color = i < hp ? SealActive : SealSpent;
            }
        }

        void ResetEncounterState()
        {
            hp = maxHp;
            phaseIndex = 0;
            state = BossState.Idle;
            stateTimer = 0f;
            invulnUntil = -99f;
            teleportMoved = false;
            MoveToPhase(0);
            if (col != null) col.enabled = true;
            if (spriteRenderer != null)
            {
                spriteRenderer.enabled = true;
                spriteRenderer.color = Color.white;
                if (idleFrames != null && idleFrames.Length > 0) spriteRenderer.sprite = idleFrames[0];
            }
            if (glow != null) glow.enabled = true;
            UpdateSeals();
        }

        public void ResetForRespawn()
        {
            ResetEncounterState();
            SetArenaHazardsSuppressed(false);
            if (bossGate != null) bossGate.Close();
        }

        void OnGUI()
        {
            if (state == BossState.Defeated || PauseMenu.Paused) return;
            if (!HazardUtil.PlayerInRect(arenaBounds)) return;
            LevelDirector dir = LevelDirector.Instance;
            LevelHUD hud = dir != null ? dir.hud : null;
            if (hud == null || hud.font == null) return;

            float s = Mathf.Max(1f, Mathf.Round(Screen.height / Mathf.Max(100f, hud.referenceHeight)));
            float cx = Screen.width * 0.5f;
            float panelW = 104f * s;
            float panelH = 20f * s;
            float x0 = cx - panelW * 0.5f;
            float y0 = 4f * s;

            Color prev = GUI.color;
            GUI.color = BarBg;
            GUI.DrawTexture(new Rect(x0, y0, panelW, panelH), Texture2D.whiteTexture);
            GUI.color = prev;

            hud.DrawText("EL VILLANO", cx, y0 + 2f * s, s, BarGold, PixelTextAlign.Center);

            float pipW = 22f * s;
            float pipH = 4f * s;
            float gap = 5f * s;
            float totalW = maxHp * pipW + (maxHp - 1) * gap;
            float px0 = cx - totalW * 0.5f;
            float py = y0 + 13f * s;
            for (int i = 0; i < maxHp; i++)
            {
                GUI.color = i < hp ? SealActive : SealSpent;
                GUI.DrawTexture(new Rect(px0 + i * (pipW + gap), py, pipW, pipH), Texture2D.whiteTexture);
            }
            GUI.color = prev;
        }
    }
}
