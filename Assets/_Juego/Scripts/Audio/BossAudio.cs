using System;
using System.Collections;
using System.Reflection;
using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Música y efectos del Jefe Final (El Villano, Nivel 3) y del final del juego. Solo observa, no cambia nada de
    /// la pelea: lee el estado del VillainBoss y del EndingSequence.
    ///  - Cuando empieza la pelea: se apaga la música del nivel, suena la entrada (boss_appear) y arranca "jefe".
    ///  - Hechizo devuelto que le pega al escudo: crystal_break. Golpe con dash: boss_hit. Teletransporte:
    ///    boss_teleport. Transformación a la Forma Verdadera: boss_appear otra vez.
    ///  - Al derrotarlo: silencio, boss_defeat, la barrera se disuelve, fanfarria (boss_victory) y música "rescate".
    ///  - Final con la Hechicera: brillo al lanzar el hechizo, destello al transformarse y música de créditos con la
    ///    tarjeta de FIN.
    /// Si el gato muere la pelea se repite desde la fase en curso y la música del jefe sigue.
    /// Las clases se buscan por nombre: si la escena no tiene jefe, este componente no se crea.
    /// </summary>
    public class BossAudio : MonoBehaviour
    {
        const float IntroLength = 2.0f;     // la entrada dura ~2.8 s con su cola; la música entra en el golpe final
        const float VictoryDelay = 1.9f;    // tras la explosión
        const float RescueDelay = 5.6f;     // tras la fanfarria

        const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;
        static readonly Type BossType = typeof(GameAudio).Assembly.GetType("PurrTales.VillainBoss");
        static readonly Type EndingType = typeof(GameAudio).Assembly.GetType("PurrTales.EndingSequence");

        Component boss;
        FieldInfo stateField, shieldField;
        string lastState = "Dormant";
        int lastShield = -1;
        bool engaged, defeated;
        Coroutine sequence;

        Component ending;
        FieldInfo endStarted, endTime;
        float lastEndTime;

        /// <summary>Lo llama GameAudio al cargar una escena: crea el BossAudio si la escena tiene jefe.</summary>
        public static void AttachIfNeeded()
        {
            if (BossType == null || FindFirstObjectByType<BossAudio>() != null) return;
            var b = FindFirstObjectByType(BossType) as Component;
            if (b == null) return;
            new GameObject("BossAudio").AddComponent<BossAudio>().Bind(b);
        }

        void Bind(Component b)
        {
            boss = b;
            stateField = BossType.GetField("state", Private);
            shieldField = BossType.GetField("shieldLeft", Private);
            if (stateField == null)
            {
                Debug.LogWarning("BossAudio: VillainBoss ya no tiene el campo 'state'; la música del jefe queda desactivada.");
                boss = null;
            }

            if (EndingType != null)
            {
                ending = FindFirstObjectByType(EndingType) as Component;
                endStarted = EndingType.GetField("started", Private);
                endTime = EndingType.GetField("t", Private);
                if (endStarted == null || endTime == null) ending = null;
            }
        }

        void Update()
        {
            if (boss != null) WatchBoss();
            if (ending != null) WatchEnding();
        }

        void WatchBoss()
        {
            string state = stateField.GetValue(boss).ToString();
            int shield = shieldField != null ? (int)shieldField.GetValue(boss) : -1;
            Vector3 pos = boss.transform.position;

            // La pelea empezó: el jefe dejó de esperar (normalmente pasa por "Intro", que puede durar un solo cuadro).
            if (!engaged && state != "Dormant" && state != "Defeated")
            {
                engaged = true;
                Cancel();
                sequence = StartCoroutine(Intro());
            }

            if (state != lastState)
            {
                switch (state)
                {
                    case "Teleport": GameAudio.PlayAt("boss_teleport", pos); break;
                    case "Hurt": GameAudio.PlayAt("boss_hit", pos); break;
                    case "Transform": GameAudio.PlayAt("boss_appear", pos); break;
                    case "Defeated":
                        if (!defeated)
                        {
                            defeated = true;
                            Cancel();
                            sequence = StartCoroutine(Victory(pos));
                        }
                        break;
                }
                // Si el jefe reaparece (por ejemplo al recargar), vuelve a sonar desde cero.
                if (state == "Dormant" && lastState == "Defeated") { defeated = false; engaged = false; }
                lastState = state;
            }

            if (lastShield >= 0 && shield >= 0 && shield < lastShield) GameAudio.PlayAt("crystal_break", pos);
            lastShield = shield;
        }

        void WatchEnding()
        {
            if (!(bool)endStarted.GetValue(ending)) { lastEndTime = 0f; return; }
            float t = (float)endTime.GetValue(ending);
            if (Passed(t, 0.05f)) { Cancel(); GameAudio.PlayMusic("rescate", 1f); }
            if (Passed(t, 3.0f)) GameAudio.Play("crystal_sparkle");    // la Hechicera lanza su hechizo
            if (Passed(t, 5.6f)) GameAudio.Play("gate_dissolve");      // destello: el gato se vuelve hechicero
            if (Passed(t, 8.0f)) GameAudio.PlayMusic("creditos", 1.5f); // tarjeta de FIN con los créditos
            lastEndTime = t;
        }

        bool Passed(float t, float at) { return lastEndTime < at && t >= at; }

        void Cancel()
        {
            if (sequence != null) StopCoroutine(sequence);
            sequence = null;
        }

        IEnumerator Intro()
        {
            GameAudio.StopMusic(0.35f);
            GameAudio.Play("boss_appear");
            yield return new WaitForSeconds(IntroLength);
            GameAudio.PlayMusic("jefe", 0.05f);
            sequence = null;
        }

        IEnumerator Victory(Vector3 pos)
        {
            GameAudio.StopMusic(0.08f);
            GameAudio.PlayAt("boss_defeat", pos);
            yield return new WaitForSeconds(0.45f);
            GameAudio.Play("gate_dissolve");
            yield return new WaitForSeconds(VictoryDelay - 0.45f);
            GameAudio.Play("boss_victory");
            yield return new WaitForSeconds(RescueDelay);
            GameAudio.PlayMusic("rescate", 1.5f);
            sequence = null;
        }
    }
}
