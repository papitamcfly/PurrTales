using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Sonidos de una escena con jugador que se obtienen de eventos y estados que ya existen
    /// (muerte, reaparición, aterrizaje, pared, portales, checkpoints, meta y vista táctica).
    /// GameAudio lo crea solo al cargar la escena; vive y muere con ella.
    /// </summary>
    public class LevelAudio : MonoBehaviour
    {
        [Tooltip("Velocidad de caída mínima para que suene el aterrizaje.")]
        public float landMinSpeed = 3f;
        [Tooltip("Fracción de la velocidad máxima de caída a partir de la cual el aterrizaje es fuerte.")]
        public float heavyLandFraction = 0.75f;

        PlayerDeathHandler player;
        PlayerMovement movement;
        Rigidbody2D body;
        PortalManager portals;
        CheckpointManager checkpoints;
        LevelGoal[] goals;
        RoomCamera roomCamera;

        bool wasGrounded = true;
        float airTime;
        float fastestFall;
        float quietLandUntil;
        bool portalsOpen;
        bool tacticalHeld;

        void Start()
        {
            player = FindFirstObjectByType<PlayerDeathHandler>();
            if (player != null)
            {
                movement = player.GetComponent<PlayerMovement>();
                body = player.GetComponent<Rigidbody2D>();
                player.Died += OnDied;
                player.Respawned += OnRespawned;
            }

            portals = PortalManager.Instance;
            if (portals != null)
            {
                portals.PortalPlaced += OnPortalPlaced;
                portals.PortalsCleared += OnPortalsCleared;
                portals.Teleported += OnTeleported;
            }

            checkpoints = CheckpointManager.Instance;
            if (checkpoints != null) checkpoints.CheckpointChanged += OnCheckpoint;

            goals = FindObjectsByType<LevelGoal>(FindObjectsSortMode.None);
            for (int i = 0; i < goals.Length; i++) goals[i].GoalReached += OnGoal;

            roomCamera = FindFirstObjectByType<RoomCamera>();
            quietLandUntil = Time.time + 0.5f;  // no sonar el primer contacto con el piso al iniciar
        }

        void OnDestroy()
        {
            GameAudio.SetLoop("wall_slide", false);
            if (player != null)
            {
                player.Died -= OnDied;
                player.Respawned -= OnRespawned;
            }
            if (portals != null)
            {
                portals.PortalPlaced -= OnPortalPlaced;
                portals.PortalsCleared -= OnPortalsCleared;
                portals.Teleported -= OnTeleported;
            }
            if (checkpoints != null) checkpoints.CheckpointChanged -= OnCheckpoint;
            if (goals != null)
                for (int i = 0; i < goals.Length; i++)
                    if (goals[i] != null) goals[i].GoalReached -= OnGoal;
        }

        void FixedUpdate()
        {
            if (player == null || movement == null || body == null) return;
            if (player.IsDead)
            {
                GameAudio.SetLoop("wall_slide", false);
                return;
            }

            bool grounded = movement.IsGrounded;
            if (!grounded)
            {
                airTime += Time.fixedDeltaTime;
                fastestFall = Mathf.Min(fastestFall, body.linearVelocity.y);
            }
            else
            {
                if (!wasGrounded && airTime > 0.05f && Time.time >= quietLandUntil)
                {
                    float fall = -fastestFall;
                    if (fall >= movement.maxFallSpeed * heavyLandFraction) GameAudio.Play("land_heavy");
                    else if (fall >= landMinSpeed) GameAudio.Play("land");
                }
                airTime = 0f;
                fastestFall = 0f;
            }
            wasGrounded = grounded;

            GameAudio.SetLoop("wall_slide", movement.IsWallSliding, 0.8f);
        }

        void Update()
        {
            if (roomCamera == null) return;
            bool held = roomCamera.TacticalHeld;
            if (held != tacticalHeld) GameAudio.Play(held ? "tactical_in" : "tactical_out");
            tacticalHeld = held;
        }

        // ------------------------------------------------------------------ eventos

        void OnDied()
        {
            GameAudio.SetLoop("wall_slide", false);
            GameAudio.Play("death");
        }

        void OnRespawned()
        {
            quietLandUntil = Time.time + 0.3f;
            wasGrounded = true;
            airTime = 0f;
            fastestFall = 0f;
            GameAudio.Play("respawn", 0.8f);
        }

        void OnPortalPlaced(Portal p)
        {
            portalsOpen = true;
        }

        void OnPortalsCleared()
        {
            // Suena solo si había portales abiertos y el gato sigue vivo (al morir ya suena la muerte).
            if (portalsOpen && player != null && !player.IsDead) GameAudio.Play("portals_clear", 0.8f);
            portalsOpen = false;
        }

        void OnTeleported(Portal entry, Portal exit, Rigidbody2D traveler)
        {
            if (exit != null) GameAudio.PlayAt("portal_enter", exit.transform.position);
        }

        void OnCheckpoint(Checkpoint cp)
        {
            GameAudio.Play("checkpoint");
        }

        void OnGoal(LevelGoal g)
        {
            GameAudio.SetLoop("wall_slide", false);
            GameAudio.StopMusic(0.3f);
            GameAudio.Play("goal");
        }
    }
}
