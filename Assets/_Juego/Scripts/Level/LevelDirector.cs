using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

namespace PurrTales
{
    /// <summary>
    /// Cerebro del nivel por salas: sala actual (cámara, respawn al entrar, título), reinicio de enemigos
    /// al reaparecer, botón de reintento, desbloqueo de la pistola de portales y efectos de impacto.
    /// </summary>
    [DisallowMultipleComponent]
    public class LevelDirector : MonoBehaviour
    {
        public static LevelDirector Instance { get; private set; }

        [Header("Nivel")]
        public int levelNumber = 1;
        public int totalGems = 10;
        public RoomZone[] rooms;

        [Header("Referencias")]
        public PlayerDeathHandler player;
        public PlayerDash playerDash;
        public PortalGun portalGun;
        public RoomCamera roomCamera;
        public LevelHUD hud;
        public AmbientMotes motes;

        [Header("Pistola de portales")]
        [Tooltip("Falso: la pistola se activa al tomar el Cascabel Arcano (sala 10).")]
        public bool portalGunUnlockedAtStart = false;

        [Header("Pruebas")]
        [Tooltip("Id de la sala donde empezar (\"\" = inicio del nivel). Útil para probar salas sueltas. Desde la 11 la pistola ya viene activa.")]
        public string startRoomId = "";

        [Header("Impacto")]
        public float deathShake = 0.18f;
        public float enemyShake = 0.1f;
        public float enemyHitStop = 0.05f;

        [Header("Avisos de primer encuentro")]
        public bool showEncounterHints = true;

        RoomZone current;
        readonly HashSet<string> visited = new HashSet<string>();
        readonly HashSet<string> hintsShown = new HashSet<string>();
        bool hitStopping;

        public RoomZone CurrentRoom { get { return current; } }
        public int VisitedCount { get { return visited.Count; } }

        void Awake()
        {
            Instance = this;
            LevelSession.Begin(totalGems);
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
            if (hitStopping) Time.timeScale = 1f;
        }

        void Start()
        {
            if (player != null)
            {
                player.Respawned += OnRespawned;
                player.Died += OnDied;
            }
            if (portalGun != null) portalGun.unlocked = portalGunUnlockedAtStart;

            RoomZone start = null;
            string sid = startRoomId;
            string pending;
            if (GameProgress.TakePendingRoom(levelNumber, out pending)) sid = pending; // CONTINUAR desde el menú
            if (!string.IsNullOrEmpty(sid)) start = FindRoom(sid);
            if (start != null && player != null && start.entryCheckpoint != null)
            {
                player.transform.position = start.entryCheckpoint.RespawnPosition;
                Rigidbody2D rb = player.GetComponent<Rigidbody2D>();
                if (rb != null) rb.position = player.transform.position;
                if (portalGun != null && start.index >= 10) portalGun.unlocked = true;
                if (CheckpointManager.Instance != null)
                {
                    CheckpointManager.Instance.initialCheckpoint = start.entryCheckpoint;
                    CheckpointManager.Instance.SetCheckpoint(start.entryCheckpoint, false);
                }
            }
            if (start == null && player != null) start = RoomAt(player.transform.position);
            if (start != null) EnterRoom(start, true);
        }

        /// <summary>
        /// Salta a la entrada de una sala (para probar): la vuelve checkpoint y reaparece ahí sin contar muerte.
        /// Lo usa el selector "IR A SALA" del menú de pausa.
        /// </summary>
        public bool WarpTo(RoomZone room)
        {
            if (room == null || room.entryCheckpoint == null || player == null || player.IsDead) return false;
            if (CheckpointManager.Instance != null) CheckpointManager.Instance.SetCheckpoint(room.entryCheckpoint, false);
            if (portalGun != null && room.index >= 10) portalGun.unlocked = true;
            player.WarpToCheckpoint();
            if (current != room) EnterRoom(room, true);
            if (roomCamera != null)
            {
                roomCamera.SetRoom(room.bounds, true);
                roomCamera.Snap();
            }
            return true;
        }

        public RoomZone FindRoom(string id)
        {
            if (rooms == null) return null;
            for (int i = 0; i < rooms.Length; i++) if (rooms[i] != null && rooms[i].roomId == id) return rooms[i];
            return null;
        }

        public RoomZone RoomAt(Vector2 p)
        {
            if (rooms == null) return null;
            for (int i = 0; i < rooms.Length; i++) if (rooms[i] != null && rooms[i].Contains(p)) return rooms[i];
            return null;
        }

        public void EnterRoom(RoomZone room, bool instant)
        {
            if (room == null || room == current) return;
            current = room;
            if (roomCamera != null) roomCamera.SetRoom(room.bounds, instant);
            if (PortalManager.Instance != null) PortalManager.Instance.ClearAllPortals();
            if (room.entryCheckpoint != null && CheckpointManager.Instance != null)
            {
                // Respawn al entrar (como Celeste). Un checkpoint de mitad de sala se activa al tocarlo.
                Checkpoint cur = CheckpointManager.Instance.CurrentCheckpoint;
                bool curInRoom = cur != null && room.Contains(cur.transform.position);
                if (!curInRoom) CheckpointManager.Instance.SetCheckpoint(room.entryCheckpoint, false);
            }
            if (motes != null) motes.SetTint(room.ambientColor);
            GameProgress.SaveRoom(levelNumber, room.roomId);
            bool first = visited.Add(room.roomId);
            if (hud != null && (first || instant)) hud.ShowRoomTitle(room);
            if (first) ShowEncounterHints(room);
        }

        // ------------------------------------------------------------------ avisos

        void ShowEncounterHints(RoomZone room)
        {
            if (!showEncounterHints || hud == null) return;
            bool practiceBat = false, realBat = false, slime = false;
            IList<CaveBat> bats = CaveBat.All;
            for (int i = 0; i < bats.Count; i++)
            {
                if (bats[i] == null || !room.Contains(bats[i].transform.position)) continue;
                if (bats[i].practice) practiceBat = true; else realBat = true;
            }
            IList<CaveSlime> slimes = CaveSlime.All;
            for (int i = 0; i < slimes.Count; i++)
                if (slimes[i] != null && room.Contains(slimes[i].transform.position)) slime = true;

            if (practiceBat) Hint("bat-practice", "MURCIÉLAGO DE PRÁCTICA", "ATRAVIÉSALO CON DASH: LO DERRIBAS Y RECUPERAS EL DASH", 4.5f);
            if (realBat)
            {
                hintsShown.Add("bat-practice");
                Hint("bat", "¡CUIDADO, MURCIÉLAGOS!", "TOCARLOS MATA - SOLO ATRAVIÉSALOS CON DASH", 4f);
            }
            if (slime) Hint("slime", "BABA DE LAS GRUTAS", "CAE ENCIMA: REBOTAS Y RECUPERAS EL DASH - DE LADO MATA", 4.5f);

            // Peligros nuevos (marea de ácido, estalactitas, arañas...): un aviso por tipo, el primero aún no visto.
            if (!practiceBat && !realBat && !slime)
            {
                string key, title, body;
                if (HazardRegistry.TryGetHint(room, hintsShown, out key, out title, out body)) Hint(key, title, body, 4.2f);
            }
        }

        void Hint(string key, string main, string sub, float seconds)
        {
            if (!hintsShown.Add(key)) return;
            hud.Toast(main, sub, seconds);
        }

        /// <summary>Lo llama el murciélago de práctica cuando el gato lo toca sin dash.</summary>
        public void OnPracticeBatBump()
        {
            if (roomCamera != null) roomCamera.Shake(0.05f, 0.08f);
            if (hud != null && hintsShown.Add("bat-bump"))
                hud.Toast("¡SIN DASH TE LASTIMA!", "ESTE SOLO EMPUJA - LOS DE MÁS ADELANTE MATAN", 3.5f, true);
        }

        void Update()
        {
            if (player == null || player.IsDead || PauseMenu.Paused) return;
            bool retry = (Keyboard.current != null && Keyboard.current.rKey.wasPressedThisFrame) ||
                         (Gamepad.current != null && Gamepad.current.buttonNorth.wasPressedThisFrame);
            if (retry) player.Die();
        }

        void OnDied()
        {
            if (roomCamera != null) roomCamera.Shake(deathShake, 0.18f);
        }

        void OnRespawned()
        {
            LevelSession.ResetAll();
            if (player != null)
            {
                RoomZone r = RoomAt(player.transform.position);
                if (r != null && r != current) EnterRoom(r, false);
            }
        }

        public void UnlockPortalGun()
        {
            if (portalGun != null) portalGun.unlocked = true;
            if (hud != null)
            {
                hud.Toast("CASCABEL ARCANO", "CLIC IZQ. PORTAL AZUL - CLIC DER. PORTAL NARANJA", 4.5f, true);
                if (roomCamera != null && roomCamera.tacticalEnabled && hintsShown.Add("tactical"))
                    hud.Toast("VISTA TÁCTICA", "MANTÉN TAB (O R3) PARA VER TODA LA SALA", 4f, false, true);
            }
        }

        /// <summary>Feedback de dash contra un enemigo: congelado cortito + temblor.</summary>
        public void OnEnemyDefeated(Vector3 at)
        {
            if (roomCamera != null) roomCamera.Shake(enemyShake, 0.12f);
            if (enemyHitStop > 0f && !hitStopping) StartCoroutine(HitStop(enemyHitStop));
        }

        IEnumerator HitStop(float seconds)
        {
            hitStopping = true;
            float prev = Time.timeScale;
            Time.timeScale = 0.02f;
            yield return new WaitForSecondsRealtime(seconds);
            Time.timeScale = prev <= 0.02f ? 1f : prev;
            hitStopping = false;
        }
    }
}
