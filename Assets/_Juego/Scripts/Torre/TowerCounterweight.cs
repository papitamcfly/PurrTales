using UnityEngine;

namespace PurrTales
{
    /// <summary>Contrapeso: dos plataformas unidas por cadena; pisar A la baja (y sube B) hasta su recorrido; pisar B regresa.</summary>
    [DefaultExecutionOrder(-110)]
    public class TowerCounterweight : TowerPiece
    {
        public TowerCounterPlatform platformA, platformB;
        public float travel = 12f;
        public SpriteRenderer[] pulleys;
        public Sprite[] pulleyFrames;
        public float Amount { get; private set; }
        float lastAmount;

        protected override void OnRestart() { Amount = 0f; }

        void FixedUpdate()
        {
            if (platformA == null || platformB == null) return;
            bool ra = platformA.IsPlayerRiding(), rb = platformB.IsPlayerRiding();
            lastAmount = Amount;
            if (ra && !rb) Amount = Mathf.Min(travel, Amount + S.counterSpeed * Time.fixedDeltaTime);
            else if (rb && !ra) Amount = Mathf.Max(0f, Amount - S.counterSpeed * Time.fixedDeltaTime);
        }

        void Update()
        {
            if (pulleys == null || pulleyFrames == null || pulleyFrames.Length == 0) return;
            bool moving = Mathf.Abs(Amount - lastAmount) > 1e-4f;
            for (int i = 0; i < pulleys.Length; i++)
                if (pulleys[i] != null && moving) SetFrame(pulleys[i], Frame(pulleyFrames, 10f));
        }
    }
}
