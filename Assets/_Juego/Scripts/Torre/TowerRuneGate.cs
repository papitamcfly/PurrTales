using UnityEngine;

namespace PurrTales
{
    /// <summary>Rejas rúnicas: sólidas; el Gong de Prisa las abre 3 campanadas. Si el gato está dentro al cerrarse, esperan.</summary>
    public class TowerRuneGate : TowerTileRun
    {
        public Sprite[] frames;           // 0 cerrada → último abierta
        bool waiting;
        float openAmount;

        protected override void OnRestart()
        {
            waiting = false;
            openAmount = 0f;
        }

        void FixedUpdate()
        {
            TowerLevel lvl = TowerLevel.Instance;
            bool open = lvl != null && lvl.GatesOpen;
            bool overlapping = PlayerOverlaps(-0.02f);
            if (!open && overlapping && solid != null && !solid.enabled) waiting = true;
            if (waiting && !overlapping) waiting = false;
            bool wasSolid = solid != null && solid.enabled;
            SetSolid(!(open || waiting));
            bool isSolid = solid != null && solid.enabled;
            if (isSolid != wasSolid && PlayerInRoom()) GameAudio.PlayAt(isSolid ? "gate_close" : "gate_open", rect.center);
        }

        void Update()
        {
            TowerLevel lvl = TowerLevel.Instance;
            bool open = solid != null && !solid.enabled;
            openAmount = Mathf.MoveTowards(openAmount, open ? 1f : 0f, Time.deltaTime * 10f);
            int last = frames.Length - 1;
            Sprite s = frames[Mathf.RoundToInt(openAmount * last)];
            SetAll(tiles, s);
            // Tic-tac en la última campanada: parpadean antes de cerrarse.
            float left = lvl != null ? lvl.GongUntil - TowerLevel.T : 0f;
            bool tick = open && left > 0f && left < S.beat && Mathf.Repeat(left, 0.3f) < 0.15f;
            TintAll(tiles, tick ? new Color(1f, 0.75f, 0.75f, 1f) : Color.white);
        }
    }
}
