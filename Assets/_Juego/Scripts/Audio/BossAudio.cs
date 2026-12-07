using System;
using System.Collections;
using System.Reflection;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace PurrTales
{
    /// <summary>
    /// Música y efectos del Jefe Final (El Villano, Nivel 3). Solo observa la pelea, no cambia nada de ella:
    ///  - Al entrar a la sala del jefe: se apaga la música del nivel, suena la entrada (boss_appear) y arranca "jefe".
    ///  - Cada golpe: boss_hit y, al teletransportarse, boss_teleport.
    ///  - Al derrotarlo: silencio, boss_defeat, la barrera se disuelve, fanfarria (boss_victory) y música "rescate".
    ///  - Si el gato sale de la sala (reaparece afuera), vuelve la música del nivel; al regresar se repite la entrada.
    /// Busca la clase VillainBoss por nombre y lee sus propiedades públicas (HP, IsDefeated), así no depende de que
    /// el Nivel 3 exista en la rama: si no está, este componente no se crea.
    /// </summary>
    public class BossAudio : MonoBehaviour
    {
        const float IntroLength = 2.0f;     // la entrada dura ~2.8 s con su cola; la música entra en el golpe final
        const float VictoryDelay = 1.9f;    // tras la explosión
        const float RescueDelay = 5.6f;     // tras la fanfarria

        static readonly Type BossType = typeof(GameAudio).Assembly.GetType("PurrTales.VillainBoss");

        Component boss;
        PropertyInfo hpProp, defeatedProp;
        FieldInfo damageField, arenaField;
        LevelGoal[] goals;
        int lastHp = -1;
        bool engaged, defeated, finished;
        Coroutine sequence;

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
            hpProp = BossType.GetProperty("HP");
            defeatedProp = BossType.GetProperty("IsDefeated");
            damageField = BossType.GetField("damageDuration");
            arenaField = BossType.GetField("arenaBounds");
            if (hpProp == null || defeatedProp == null)
            {
                Debug.LogWarning("BossAudio: VillainBoss ya no tiene HP / IsDefeated; la música del jefe queda desactivada.");
                enabled = false;
            }
        }

        void OnEnable()
        {
            goals = FindObjectsByType<LevelGoal>(FindObjectsSortMode.None);
            for (int i = 0; i < goals.Length; i++) goals[i].GoalReached += OnGoal;
        }

        void OnDisable()
        {
            if (goals == null) return;
            for (int i = 0; i < goals.Length; i++) if (goals[i] != null) goals[i].GoalReached -= OnGoal;
        }

        void OnGoal(LevelGoal g)
        {
            // La meta tiene su propio sonido (LevelAudio): aquí solo se cancela lo pendiente.
            finished = true;
            Cancel();
        }

        void Update()
        {
            if (boss == null || finished) return;
            int hp = (int)hpProp.GetValue(boss);
            bool isDefeated = (bool)defeatedProp.GetValue(boss);
            Vector3 pos = boss.transform.position;

            if (isDefeated)
            {
                if (!defeated)
                {
                    defeated = true;
                    Cancel();
                    sequence = StartCoroutine(Victory(pos));
                }
                lastHp = hp;
                return;
            }
            if (defeated)      // el combate se reinició (por ejemplo al reaparecer): se vuelve a escuchar desde cero
            {
                defeated = false;
                engaged = false;
                Cancel();
            }

            bool inRoom = InBossRoom(pos);
            if (inRoom && !engaged)
            {
                engaged = true;
                Cancel();
                sequence = StartCoroutine(Intro());
            }
            else if (!inRoom && engaged)
            {
                engaged = false;
                Cancel();
                GameAudio.PlayMusic(LevelMusic(), 0.8f);
            }

            if (lastHp >= 0 && hp < lastHp && engaged)
            {
                GameAudio.PlayAt("boss_hit", pos);
                float wait = damageField != null ? (float)damageField.GetValue(boss) : 0.26f;
                StartCoroutine(After(wait, "boss_teleport"));
            }
            lastHp = hp;
        }

        bool InBossRoom(Vector3 bossPos)
        {
            LevelDirector d = LevelDirector.Instance;
            RoomZone bossRoom = d != null ? d.RoomAt(bossPos) : null;
            if (bossRoom != null) return d.CurrentRoom == bossRoom;
            // Respaldo: la arena que define el propio jefe.
            Vector2 p;
            if (arenaField == null || !HazardUtil.TryPlayerPosition(out p)) return false;
            Rect arena = (Rect)arenaField.GetValue(boss);
            return arena.width > 0f && arena.Contains(p);
        }

        static string LevelMusic()
        {
            int level = LevelCatalog.LevelForScene(SceneManager.GetActiveScene().name);
            return level > 0 ? "nivel" + level : null;
        }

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

        static IEnumerator After(float seconds, string id)
        {
            yield return new WaitForSeconds(seconds);
            GameAudio.Play(id);
        }
    }
}
