using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Pasadizo secreto (detrás de un estandarte): parado ahí y presionando arriba, el gato pasa a otra sala
    /// (la cara B). En la salida de la cara B, un pasadizo automático lo regresa a la sala siguiente.
    /// </summary>
    public class TowerPassage : TowerPiece
    {
        public Rect area;
        public RoomZone targetRoom;
        [Tooltip("Verdadero = se usa presionando arriba; falso = se cruza al tocarlo (salida de cara B).")]
        public bool pressUp = true;
        public string hintTitle = "PASADIZO SECRETO";
        public string hintBody = "PRESIONA ARRIBA DETRÁS DEL ESTANDARTE";
        public SpriteRenderer banner, glow;
        public Sprite[] bannerFrames;
        bool hinted;
        float usedAt = -9f;

        void FixedUpdate()
        {
            TowerPlayer p = TowerPlayer.Instance;
            Bounds b;
            if (targetRoom == null || p == null || !p.Alive || !p.TryBounds(out b)) return;
            if (!area.Contains(b.center)) return;
            if (Time.time - usedAt < 0.5f) return;
            if (pressUp)
            {
                PlayerInputReader input = p.movement.input;
                if (!hinted) { hinted = true; TowerLevel.Toast(hintTitle, hintBody, 3f); }
                if (input == null || input.Move.y < 0.6f || !(p.movement.IsGrounded || p.movement.CheckGrounded())) return;
            }
            usedAt = Time.time;
            Travel(p);
        }

        void Travel(TowerPlayer p)
        {
            Checkpoint cp = targetRoom.entryCheckpoint;
            if (cp == null) return;
            Vector3 to = cp.RespawnPosition;
            if (p.dash != null && p.dash.IsDashing) p.dash.CancelDash();
            p.movement.EndLaunch();
            p.body.position = to;
            p.body.linearVelocity = Vector2.zero;
            p.transform.position = to;
            TrailRenderer trail = p.GetComponentInChildren<TrailRenderer>();
            if (trail != null) trail.Clear();
            if (PortalManager.Instance != null) PortalManager.Instance.ClearAllPortals();
            if (CheckpointManager.Instance != null) CheckpointManager.Instance.SetCheckpoint(cp, false);
            if (LevelDirector.Instance != null) LevelDirector.Instance.EnterRoom(targetRoom, true);
        }

        void Update()
        {
            if (banner != null) SetFrame(banner, Frame(bannerFrames, 8f));
            if (glow != null)
            {
                Color c = glow.color;
                c.a = 0.18f + 0.1f * Mathf.Sin(Time.time * 2.5f);
                glow.color = c;
            }
        }
    }
}
