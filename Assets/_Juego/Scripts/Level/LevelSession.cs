using System;
using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Estado de la partida en curso dentro de un nivel: gemas tomadas (sobreviven a las muertes)
    /// y el registro de objetos que se reinician al reaparecer (murciélagos, babas...).
    /// </summary>
    public static class LevelSession
    {
        static readonly HashSet<string> gems = new HashSet<string>();
        static readonly List<ILevelResettable> resettables = new List<ILevelResettable>();

        public static int Gems { get { return gems.Count; } }
        public static int TotalGems { get; private set; }
        public static event Action<int> GemsChanged;

        public static void Begin(int totalGems)
        {
            gems.Clear();
            TotalGems = totalGems;
            if (GemsChanged != null) GemsChanged(0);
        }

        public static bool HasGem(string id)
        {
            return gems.Contains(id);
        }

        public static bool CollectGem(string id)
        {
            if (string.IsNullOrEmpty(id) || !gems.Add(id)) return false;
            if (GemsChanged != null) GemsChanged(gems.Count);
            return true;
        }

        public static void Register(ILevelResettable r)
        {
            if (r != null && !resettables.Contains(r)) resettables.Add(r);
        }

        public static void Unregister(ILevelResettable r)
        {
            resettables.Remove(r);
        }

        /// <summary>Reinicia todo lo registrado (lo llama LevelDirector al reaparecer el jugador).</summary>
        public static void ResetAll()
        {
            for (int i = resettables.Count - 1; i >= 0; i--)
            {
                ILevelResettable r = resettables[i];
                if (r == null || (r is UnityEngine.Object && (UnityEngine.Object)r == null)) { resettables.RemoveAt(i); continue; }
                r.ResetForRespawn();
            }
        }
    }

    /// <summary>Objetos de nivel que vuelven a su estado inicial cuando el jugador reaparece.</summary>
    public interface ILevelResettable
    {
        void ResetForRespawn();
    }
}
