using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace PurrTales
{
    /// <summary>
    /// Audio del juego (efectos y música). Se crea solo al arrancar y persiste entre escenas:
    /// no hay que agregarlo a ninguna escena.
    ///
    /// Efectos:  Assets/_Juego/Resources/Audio/SFX/&lt;id&gt;.wav  (variantes: &lt;id&gt;__1.wav, &lt;id&gt;__2.wav ...)
    /// Música:   Assets/_Juego/Resources/Audio/Music/&lt;id&gt;.(wav|ogg|mp3)  ids: menu, mapa, nivel1, nivel2, nivel3
    /// Si falta un archivo, simplemente no suena (no hay errores).
    ///
    /// Uso:
    ///   GameAudio.Play("gem");                       // sonido de interfaz / del jugador
    ///   GameAudio.PlayAt("geyser_erupt", position);  // sonido del mundo: se apaga si está fuera de cámara
    ///   GameAudio.SetLoop("wall_slide", true);       // bucle encendido/apagado
    /// </summary>
    public class GameAudio : MonoBehaviour
    {
        const string SfxFolder = "Audio/SFX";
        const string MusicFolder = "Audio/Music";
        const int Voices = 24;

        /// <summary>Nivel de la música en la mezcla (para que no tape los efectos) antes de la preferencia del jugador.</summary>
        const float MusicMix = 0.55f;
        /// <summary>Volumen de la música respecto al general (mezcla × opción MÚSICA). Lo actualiza ApplyVolumeSettings.</summary>
        public static float MusicVolume = MusicMix;
        /// <summary>Volumen de los efectos respecto al general (opción EFECTOS). Lo actualiza ApplyVolumeSettings.</summary>
        public static float SfxVolume = 1f;
        /// <summary>Distancia (unidades) fuera de la cámara en la que un sonido del mundo se apaga por completo.</summary>
        public static float OffscreenFade = 6f;

        // Sonidos que no deben variar de tono (melodías, jingles y menú).
        static readonly HashSet<string> NoPitchJitter = new HashSet<string>
        {
            "goal", "bell_pickup", "checkpoint", "gem", "dash_recharge", "respawn",
            "ui_move", "ui_confirm", "ui_back", "ui_tick", "map_enter", "map_locked", "toast",
            "boss_appear", "boss_victory", "gate_dissolve", "rush_done", "rush_chime", "pause_open", "pause_close",
        };

        static GameAudio instance;

        readonly Dictionary<string, AudioClip[]> clips = new Dictionary<string, AudioClip[]>();
        readonly Dictionary<string, float> lastPlayed = new Dictionary<string, float>();
        readonly Dictionary<string, AudioSource> loops = new Dictionary<string, AudioSource>();
        readonly Dictionary<string, float> loopBase = new Dictionary<string, float>();
        // Bucles del mundo (sierra, viento, niebla...): cada pieza pide su volumen en el cuadro y gana el más alto.
        readonly Dictionary<string, float> ambientWanted = new Dictionary<string, float>();
        readonly Dictionary<string, AudioSource> ambient = new Dictionary<string, AudioSource>();
        readonly List<string> ambientIds = new List<string>();
        AudioSource[] voices;
        int nextVoice;

        AudioSource musicA, musicB;
        string musicId;
        Coroutine musicFade;

        // ------------------------------------------------------------------ arranque

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Bootstrap()
        {
            if (instance != null) return;
            var go = new GameObject("GameAudio");
            DontDestroyOnLoad(go);
            instance = go.AddComponent<GameAudio>();
            instance.Init();
        }

        void Init()
        {
            voices = new AudioSource[Voices];
            for (int i = 0; i < Voices; i++) voices[i] = NewSource("Voz " + i);
            musicA = NewSource("Musica A");
            musicB = NewSource("Musica B");
            musicA.loop = musicB.loop = true;

            foreach (AudioClip c in Resources.LoadAll<AudioClip>(SfxFolder))
            {
                string id = c.name;
                int cut = id.IndexOf("__");
                if (cut > 0) id = id.Substring(0, cut);
                AudioClip[] list;
                clips[id] = clips.TryGetValue(id, out list) ? Append(list, c) : new[] { c };
            }

            SceneManager.sceneLoaded += OnSceneLoaded;
            ApplyVolumeSettings();
        }

        /// <summary>
        /// Aplica los volúmenes guardados (general, música y efectos). Lo llama el menú de opciones al cambiarlos;
        /// lo que ya está sonando se ajusta al momento.
        /// </summary>
        public static void ApplyVolumeSettings()
        {
            AudioListener.volume = GameProgress.MasterVolume;
            MusicVolume = MusicMix * GameProgress.MusicVolume;
            SfxVolume = GameProgress.SfxVolume;
            if (instance == null) return;
            if (instance.musicFade == null && instance.musicA != null && instance.musicA.isPlaying) instance.musicA.volume = MusicVolume;
            foreach (KeyValuePair<string, AudioSource> kv in instance.loops)
            {
                float baseVol;
                if (kv.Value != null && instance.loopBase.TryGetValue(kv.Key, out baseVol)) kv.Value.volume = Mathf.Clamp01(baseVol * SfxVolume);
            }
        }

        void OnDestroy()
        {
            SceneManager.sceneLoaded -= OnSceneLoaded;
            if (instance == this) instance = null;
        }

        AudioSource NewSource(string name)
        {
            var go = new GameObject(name);
            go.transform.SetParent(transform, false);
            var s = go.AddComponent<AudioSource>();
            s.playOnAwake = false;
            s.spatialBlend = 0f;
            return s;
        }

        static AudioClip[] Append(AudioClip[] list, AudioClip c)
        {
            var r = new AudioClip[list.Length + 1];
            list.CopyTo(r, 0);
            r[list.Length] = c;
            return r;
        }

        // Al darle Play a una escena desde el editor, Unity puede no avisar sceneLoaded de esa primera escena:
        // si en el primer frame todavía no se atendió ninguna, se atiende la activa.
        void Start()
        {
            if (!sceneHandled) OnSceneLoaded(SceneManager.GetActiveScene(), LoadSceneMode.Single);
        }

        bool sceneHandled;

        void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            if (mode != LoadSceneMode.Single) return;
            sceneHandled = true;
            StopAllLoops();
            PlayMusic(MusicForScene(scene.name));
            if (FindFirstObjectByType<PlayerDeathHandler>() != null && FindFirstObjectByType<LevelAudio>() == null)
                new GameObject("LevelAudio").AddComponent<LevelAudio>();
            BossAudio.AttachIfNeeded();   // solo hace algo si la escena tiene al Villano
        }

        static string MusicForScene(string sceneName)
        {
            if (sceneName == LevelCatalog.MainMenuScene) return "menu";
            if (sceneName == LevelCatalog.MapScene) return "mapa";
            int level = LevelCatalog.LevelForScene(sceneName);
            return level > 0 ? "nivel" + level : null;
        }

        // ------------------------------------------------------------------ efectos

        /// <summary>Reproduce un efecto sin posición (jugador, interfaz).</summary>
        public static void Play(string id, float volume = 1f)
        {
            if (instance != null) instance.PlayInternal(id, volume);
        }

        /// <summary>Reproduce un efecto del mundo: suena completo dentro de la cámara y se apaga al alejarse de ella.</summary>
        public static void PlayAt(string id, Vector3 position, float volume = 1f)
        {
            if (instance == null) return;
            float k = OnScreenFactor(position);
            if (k <= 0.01f) return;
            instance.PlayInternal(id, volume * k);
        }

        void PlayInternal(string id, float volume)
        {
            AudioClip[] list;
            if (string.IsNullOrEmpty(id) || !clips.TryGetValue(id, out list) || list.Length == 0) return;

            // Evita que el mismo efecto se apile en el mismo instante (triggers que se repiten cada frame).
            float now = Time.unscaledTime;
            float last;
            if (lastPlayed.TryGetValue(id, out last) && now - last < 0.04f) return;
            lastPlayed[id] = now;

            AudioSource s = FreeVoice();
            s.clip = list[list.Length == 1 ? 0 : Random.Range(0, list.Length)];
            s.volume = Mathf.Clamp01(volume * SfxVolume);
            s.pitch = NoPitchJitter.Contains(id) ? 1f : Random.Range(0.95f, 1.05f);
            s.loop = false;
            s.Play();
        }

        AudioSource FreeVoice()
        {
            for (int i = 0; i < voices.Length; i++)
            {
                AudioSource v = voices[(nextVoice + i) % voices.Length];
                if (!v.isPlaying)
                {
                    nextVoice = (nextVoice + i + 1) % voices.Length;
                    return v;
                }
            }
            AudioSource stolen = voices[nextVoice];
            nextVoice = (nextVoice + 1) % voices.Length;
            return stolen;
        }

        static float OnScreenFactor(Vector3 p)
        {
            Camera cam = Camera.main;
            if (cam == null || !cam.orthographic) return 1f;
            Vector3 c = cam.transform.position;
            float halfH = cam.orthographicSize;
            float halfW = halfH * cam.aspect;
            float dx = Mathf.Max(0f, Mathf.Abs(p.x - c.x) - halfW);
            float dy = Mathf.Max(0f, Mathf.Abs(p.y - c.y) - halfH);
            float d = Mathf.Sqrt(dx * dx + dy * dy);
            return Mathf.Clamp01(1f - d / Mathf.Max(0.01f, OffscreenFade));
        }

        // ------------------------------------------------------------------ bucles

        /// <summary>Enciende o apaga un efecto en bucle (por ejemplo "wall_slide").</summary>
        public static void SetLoop(string id, bool on, float volume = 1f)
        {
            if (instance != null) instance.SetLoopInternal(id, on, volume);
        }

        void SetLoopInternal(string id, bool on, float volume)
        {
            AudioSource s;
            loops.TryGetValue(id, out s);
            if (!on)
            {
                if (s != null && s.isPlaying) s.Stop();
                return;
            }
            AudioClip[] list;
            if (!clips.TryGetValue(id, out list) || list.Length == 0) return;
            if (s == null)
            {
                s = NewSource("Bucle " + id);
                s.loop = true;
                loops[id] = s;
            }
            loopBase[id] = volume;
            s.volume = Mathf.Clamp01(volume * SfxVolume);
            if (!s.isPlaying)
            {
                s.clip = list[0];
                s.Play();
            }
        }

        void StopAllLoops()
        {
            foreach (AudioSource s in loops.Values) if (s != null) s.Stop();
            foreach (AudioSource s in ambient.Values) if (s != null) { s.Stop(); s.volume = 0f; }
            ambientWanted.Clear();
        }

        /// <summary>
        /// Pide un bucle de ambiente a cierto volumen (0..1) durante este cuadro. Llamar en Update mientras deba sonar:
        /// si varias piezas piden el mismo bucle gana la más fuerte, y cuando nadie lo pide se apaga con fundido.
        /// En pausa se silencia solo.
        /// </summary>
        public static void RequestLoop(string id, float volume)
        {
            if (instance == null || volume <= 0f) return;
            float cur;
            if (!instance.ambientWanted.TryGetValue(id, out cur) || volume > cur) instance.ambientWanted[id] = Mathf.Clamp01(volume);
        }

        void LateUpdate()
        {
            foreach (string id in ambientWanted.Keys)
                if (!ambient.ContainsKey(id))
                {
                    AudioClip[] list;
                    if (!clips.TryGetValue(id, out list) || list.Length == 0) continue;
                    AudioSource src = NewSource("Ambiente " + id);
                    src.loop = true;
                    src.clip = list[0];
                    src.volume = 0f;
                    ambient[id] = src;
                }

            ambientIds.Clear();
            ambientIds.AddRange(ambient.Keys);
            bool paused = Time.timeScale <= 0f;
            for (int i = 0; i < ambientIds.Count; i++)
            {
                string id = ambientIds[i];
                AudioSource src = ambient[id];
                float want;
                ambientWanted.TryGetValue(id, out want);
                float target = paused ? 0f : want * SfxVolume;
                src.volume = Mathf.MoveTowards(src.volume, target, Time.unscaledDeltaTime * 2.5f);
                if (src.volume > 0.001f && !src.isPlaying)
                {
                    src.time = Random.Range(0f, src.clip.length * 0.9f);   // que dos niveles no empiecen igual
                    src.Play();
                }
                else if (src.volume <= 0.001f && src.isPlaying && target <= 0f) src.Stop();
            }
            ambientWanted.Clear();
        }

        // ------------------------------------------------------------------ música

        /// <summary>Cambia la música con un fundido. null o un id sin archivo = silencio.</summary>
        public static void PlayMusic(string id, float fade = 0.8f)
        {
            if (instance != null) instance.PlayMusicInternal(id, fade);
        }

        /// <summary>Baja la música a silencio (por ejemplo para la fanfarria de la meta).</summary>
        public static void StopMusic(float fade = 0.4f)
        {
            if (instance != null) instance.PlayMusicInternal(null, fade);
        }

        void PlayMusicInternal(string id, float fade)
        {
            AudioClip clip = string.IsNullOrEmpty(id) ? null : Resources.Load<AudioClip>(MusicFolder + "/" + id);
            if (clip == null) id = null;
            if (id == musicId && (id == null || musicA.isPlaying)) return;
            musicId = id;

            // Si un fundido anterior seguía en curso, la pista que se estaba yendo se corta ya.
            if (musicFade != null)
            {
                StopCoroutine(musicFade);
                musicFade = null;
                musicB.Stop();
                musicB.volume = 0f;
            }

            AudioSource from = musicA, to = musicB;
            musicA = to;
            musicB = from;
            if (clip != null)
            {
                to.clip = clip;
                to.volume = 0f;
                to.Play();
            }
            musicFade = StartCoroutine(Crossfade(from, clip != null ? to : null, fade));
        }

        IEnumerator Crossfade(AudioSource from, AudioSource to, float time)
        {
            float startFrom = from.volume;
            float t = 0f;
            while (t < time)
            {
                t += Time.unscaledDeltaTime;
                float k = Mathf.Clamp01(t / Mathf.Max(0.01f, time));
                from.volume = startFrom * (1f - k);
                if (to != null) to.volume = MusicVolume * k;
                yield return null;
            }
            from.Stop();
            from.volume = 0f;
            if (to != null) to.volume = MusicVolume;
            musicFade = null;
        }
    }
}
