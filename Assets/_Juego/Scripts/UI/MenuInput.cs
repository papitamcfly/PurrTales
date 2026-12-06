using UnityEngine;
using UnityEngine.InputSystem;

namespace PurrTales
{
    /// <summary>
    /// Lectura de input para menús (teclado, gamepad y mouse) con auto-repetición al mantener una dirección.
    /// Se calcula una sola vez por cuadro aunque lo consulten varios componentes.
    /// </summary>
    public static class MenuInput
    {
        const float FirstRepeatDelay = 0.35f;
        const float RepeatInterval = 0.11f;
        const float StickThreshold = 0.5f;

        static int cachedFrame = -1;
        static Vector2Int navigate;
        static bool submit, back, pointerClicked, pointerMoved;
        static Vector2 pointerScreen, lastPointerScreen;

        static Vector2Int heldDir;
        static float holdTimer;

        /// <summary>Pulso de navegación (-1/0/1 por eje). Y positivo = arriba.</summary>
        public static Vector2Int Navigate { get { Refresh(); return navigate; } }
        public static bool Submit { get { Refresh(); return submit; } }
        public static bool Back { get { Refresh(); return back; } }
        public static bool PointerClicked { get { Refresh(); return pointerClicked; } }
        public static bool PointerMoved { get { Refresh(); return pointerMoved; } }
        public static Vector2 PointerScreen { get { Refresh(); return pointerScreen; } }

        public static Vector2 PointerWorld(Camera cam)
        {
            Refresh();
            if (cam == null) return Vector2.zero;
            Vector3 w = cam.ScreenToWorldPoint(new Vector3(pointerScreen.x, pointerScreen.y, Mathf.Abs(cam.transform.position.z)));
            return new Vector2(w.x, w.y);
        }

        static void Refresh()
        {
            if (cachedFrame == Time.frameCount) return;
            cachedFrame = Time.frameCount;

            Keyboard kb = Keyboard.current;
            Gamepad gp = Gamepad.current;
            Mouse mouse = Mouse.current;

            // ---- Dirección mantenida ----
            Vector2Int dir = Vector2Int.zero;
            if (kb != null)
            {
                if (kb.upArrowKey.isPressed || kb.wKey.isPressed) dir.y += 1;
                if (kb.downArrowKey.isPressed || kb.sKey.isPressed) dir.y -= 1;
                if (kb.rightArrowKey.isPressed || kb.dKey.isPressed) dir.x += 1;
                if (kb.leftArrowKey.isPressed || kb.aKey.isPressed) dir.x -= 1;
            }
            if (gp != null)
            {
                Vector2 v = gp.dpad.ReadValue() + gp.leftStick.ReadValue();
                if (v.y > StickThreshold) dir.y = 1; else if (v.y < -StickThreshold) dir.y = -1;
                if (v.x > StickThreshold) dir.x = 1; else if (v.x < -StickThreshold) dir.x = -1;
            }
            dir.x = Mathf.Clamp(dir.x, -1, 1);
            dir.y = Mathf.Clamp(dir.y, -1, 1);

            navigate = Vector2Int.zero;
            if (dir != heldDir)
            {
                heldDir = dir;
                holdTimer = 0f;
                navigate = dir;
            }
            else if (dir != Vector2Int.zero)
            {
                holdTimer += Time.unscaledDeltaTime;
                if (holdTimer >= FirstRepeatDelay)
                {
                    holdTimer -= RepeatInterval;
                    navigate = dir;
                }
            }

            // ---- Botones ----
            submit = false;
            back = false;
            if (kb != null)
            {
                submit |= kb.enterKey.wasPressedThisFrame || kb.numpadEnterKey.wasPressedThisFrame || kb.spaceKey.wasPressedThisFrame;
                back |= kb.escapeKey.wasPressedThisFrame || kb.backspaceKey.wasPressedThisFrame;
            }
            if (gp != null)
            {
                submit |= gp.buttonSouth.wasPressedThisFrame || gp.startButton.wasPressedThisFrame;
                back |= gp.buttonEast.wasPressedThisFrame;
            }

            // ---- Mouse ----
            pointerClicked = false;
            pointerMoved = false;
            if (mouse != null)
            {
                pointerScreen = mouse.position.ReadValue();
                pointerMoved = (pointerScreen - lastPointerScreen).sqrMagnitude > 1f;
                lastPointerScreen = pointerScreen;
                pointerClicked = mouse.leftButton.wasPressedThisFrame;
            }
        }
    }
}
