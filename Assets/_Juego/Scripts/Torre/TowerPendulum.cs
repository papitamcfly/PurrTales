using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>Péndulo de hacha: oscila ±amp grados con el reloj de la sala; la hoja (radio 0.6) mata.</summary>
    public class TowerPendulum : TowerPiece
    {
        public Vector2 pivot;
        public float length = 7.5f, amplitude = 60f, period = 2.4f, offset, radius = 0.6f;
        public Transform blade;
        public SpriteRenderer bladeRenderer;
        public Sprite[] bladeFrames;
        public Transform[] links;

        public Vector2 BladePos { get; private set; }
        float angle;

        float lastAngle;

        void FixedUpdate()
        {
            Compute();
            // zumbido cuando la hoja pasa por abajo (lo más rápido del vaivén)
            if (Mathf.Sign(angle) != Mathf.Sign(lastAngle) && PlayerInRoom()) GameAudio.PlayAt("pendulum_swish", BladePos);
            lastAngle = angle;
            PlayerDeathHandler p = HazardUtil.LivePlayer;
            if (p != null && HazardUtil.CircleHitsPlayer(BladePos, radius)) p.Die();
        }

        void Compute()
        {
            angle = amplitude * Mathf.Deg2Rad * Mathf.Sin(2f * Mathf.PI * (T + offset) / Mathf.Max(0.01f, period));
            BladePos = pivot + new Vector2(Mathf.Sin(angle), -Mathf.Cos(angle)) * length;
        }

        void Update()
        {
            Compute();
            if (blade != null)
            {
                blade.position = new Vector3(BladePos.x, BladePos.y, blade.position.z);
                blade.rotation = Quaternion.Euler(0f, 0f, angle * Mathf.Rad2Deg);
            }
            // destello del filo en el punto más bajo
            if (bladeRenderer != null && bladeFrames != null && bladeFrames.Length > 0)
            {
                float k = Mathf.Abs(Mathf.Sin(angle * 0.5f));
                SetFrame(bladeRenderer, k < 0.06f ? bladeFrames[Mathf.Min(1 + Mathf.FloorToInt(Time.time * 20f) % 3, bladeFrames.Length - 1)] : bladeFrames[0]);
            }
            if (links == null) return;
            for (int i = 0; i < links.Length; i++)
            {
                if (links[i] == null) continue;
                float f = (i + 0.5f) / links.Length;
                Vector2 q = Vector2.Lerp(pivot, BladePos, f * (length - 0.8f) / length);
                links[i].position = new Vector3(q.x, q.y, links[i].position.z);
                links[i].rotation = Quaternion.Euler(0f, 0f, angle * Mathf.Rad2Deg);
            }
        }
    }
}
