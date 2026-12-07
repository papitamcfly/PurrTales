using System;
using System.Collections;
using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Lista vertical de botones navegable con teclado, gamepad y mouse, con cursor de patita.
    /// Eventos: Submitted(index), Adjusted(index, dir) para izquierda/derecha, BackRequested.
    /// Ignora el input del cuadro en que se activa (evita que un Enter abra y confirme a la vez).
    /// </summary>
    public class PixelMenu : MonoBehaviour
    {
        public MenuButtonView[] items;
        public Transform cursor;
        [Tooltip("Desplazamiento del cursor respecto al borde izquierdo del botón, en píxeles.")]
        public Vector2 cursorOffsetPx = new Vector2(-11f, 0f);
        public float pixelsPerUnit = 16f;
        public bool wrap = true;
        public Camera pointerCamera;
        [Tooltip("Tiempo que se muestra el botón presionado antes de ejecutar la acción.")]
        public float pressFeedbackTime = 0.08f;

        public int Selected { get; private set; }
        public bool AcceptInput { get; set; }

        public event Action<int> Submitted;
        public event Action<int, int> Adjusted;
        public event Action BackRequested;

        int enabledFrame = -1;
        bool pressing;

        void Awake()
        {
            AcceptInput = true;
        }

        void OnEnable()
        {
            enabledFrame = Time.frameCount;
            pressing = false;
            Select(Mathf.Clamp(Selected, 0, Mathf.Max(0, Count - 1)), true);
        }

        int Count { get { return items != null ? items.Length : 0; } }

        void Update()
        {
            if (!AcceptInput || pressing || Count == 0 || Time.frameCount == enabledFrame) return;
            if (SceneFlow.IsTransitioning) return;

            Vector2Int nav = MenuInput.Navigate;
            if (nav.y != 0) Move(-nav.y);
            if (nav.x != 0 && Adjusted != null) Adjusted(Selected, nav.x);

            Camera cam = pointerCamera != null ? pointerCamera : Camera.main;
            if (cam != null && (MenuInput.PointerMoved || MenuInput.PointerClicked))
            {
                Vector2 world = MenuInput.PointerWorld(cam);
                for (int i = 0; i < Count; i++)
                {
                    if (items[i] == null || !items[i].interactable || !items[i].Contains(world)) continue;
                    if (i != Selected) Select(i, false);
                    if (MenuInput.PointerClicked)
                    {
                        Submit();
                        return;
                    }
                    break;
                }
            }

            if (MenuInput.Submit) Submit();
            else if (MenuInput.Back && BackRequested != null)
            {
                GameAudio.Play("ui_back");
                BackRequested();
            }
        }

        void Move(int delta)
        {
            int n = Count;
            int i = Selected;
            for (int step = 0; step < n; step++)
            {
                i += delta;
                if (wrap) i = (i % n + n) % n;
                else i = Mathf.Clamp(i, 0, n - 1);
                if (items[i] != null && items[i].interactable) break;
            }
            Select(i, false);
        }

        public void Select(int index, bool force)
        {
            if (Count == 0) return;
            index = Mathf.Clamp(index, 0, Count - 1);
            if (!force && index == Selected) return;
            if (!force) GameAudio.Play("ui_move");
            Selected = index;
            for (int i = 0; i < Count; i++)
            {
                if (items[i] != null) items[i].SetVisual(i == Selected, false);
            }
            if (cursor != null && items[Selected] != null)
            {
                Vector3 a = items[Selected].LeftAnchor;
                cursor.position = new Vector3(a.x + cursorOffsetPx.x / pixelsPerUnit, a.y + cursorOffsetPx.y / pixelsPerUnit, cursor.position.z);
            }
        }

        public void Refresh()
        {
            Select(Selected, true);
        }

        void Submit()
        {
            if (items[Selected] == null || !items[Selected].interactable) return;
            GameAudio.Play("ui_confirm");
            StartCoroutine(SubmitRoutine(Selected));
        }

        IEnumerator SubmitRoutine(int index)
        {
            pressing = true;
            items[index].SetVisual(true, true);
            float t = 0f;
            while (t < pressFeedbackTime)
            {
                t += Time.unscaledDeltaTime;
                yield return null;
            }
            pressing = false;
            if (items[index] != null) items[index].SetVisual(index == Selected, false);
            if (Submitted != null) Submitted(index);
        }
    }
}
