using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Forma de hechicero del gato (final del juego). Esconde el sprite del gato y dibuja al hechicero
    /// (Hechicero.png, 32x32: 0-3 idle, 4-7 caminar, 8 salto, 9 caída, 10-13 conjurar) siguiendo el movimiento del
    /// jugador. Los controles y la colisión no cambian: solo cambia cómo se ve.
    /// </summary>
    public class SorcererForm : MonoBehaviour
    {
        public Sprite[] idleFrames;
        public Sprite[] walkFrames;
        public Sprite jumpFrame;
        public Sprite fallFrame;
        public Sprite[] castFrames;

        PlayerMovement movement;
        Rigidbody2D rb;
        Collider2D bodyCol;
        SpriteRenderer catRenderer;
        Animator catAnimator;
        SpriteRenderer sr;
        float animTimer;
        float castUntil = -1f;

        public bool Active { get { return sr != null && sr.enabled; } }

        /// <summary>Convierte al gato en hechicero (idempotente).</summary>
        public static SorcererForm Apply(GameObject player, Sprite[] sheet)
        {
            if (player == null || sheet == null || sheet.Length < 14) return null;
            SorcererForm f = player.GetComponent<SorcererForm>();
            if (f == null) f = player.AddComponent<SorcererForm>();
            f.idleFrames = HazardUtil.Range(sheet, 0, 4);
            f.walkFrames = HazardUtil.Range(sheet, 4, 4);
            f.jumpFrame = sheet[8];
            f.fallFrame = sheet[9];
            f.castFrames = HazardUtil.Range(sheet, 10, 4);
            f.Activate();
            return f;
        }

        void Activate()
        {
            movement = GetComponent<PlayerMovement>();
            rb = GetComponent<Rigidbody2D>();
            bodyCol = GetComponent<Collider2D>();
            catRenderer = movement != null ? movement.spriteRenderer : GetComponentInChildren<SpriteRenderer>();
            catAnimator = movement != null ? movement.animator : null;

            if (sr == null)
            {
                var go = new GameObject("Hechicero");
                go.transform.SetParent(transform, false);
                sr = go.AddComponent<SpriteRenderer>();
                if (catRenderer != null)
                {
                    sr.sharedMaterial = catRenderer.sharedMaterial;
                    sr.sortingLayerID = catRenderer.sortingLayerID;
                    sr.sortingOrder = catRenderer.sortingOrder + 1;
                }
                else sr.sortingOrder = 20;
            }
            sr.enabled = true;
            if (catRenderer != null) catRenderer.enabled = false;
            if (catAnimator != null) catAnimator.enabled = false;
            LateUpdate();
        }

        /// <summary>Pose de conjuro (brazo en alto) durante unos segundos.</summary>
        public void Cast(float seconds)
        {
            castUntil = Time.time + seconds;
        }

        void LateUpdate()
        {
            if (sr == null) return;
            // el cuerpo del gato lo puede volver a prender el respawn: mantenerlo oculto
            if (catRenderer != null && catRenderer.enabled) catRenderer.enabled = false;

            animTimer += Time.deltaTime;
            Vector2 v = rb != null ? rb.linearVelocity : Vector2.zero;
            bool grounded = movement == null || movement.IsGrounded;
            Sprite sp;
            if (Time.time < castUntil) sp = HazardUtil.Loop(castFrames, animTimer, 0.14f);
            else if (!grounded) sp = v.y > 0.5f ? jumpFrame : fallFrame;
            else if (Mathf.Abs(v.x) > 0.6f) sp = HazardUtil.Loop(walkFrames, animTimer, 0.11f);
            else sp = HazardUtil.Loop(idleFrames, animTimer, 0.16f);
            if (sp != null) sr.sprite = sp;
            if (movement != null) sr.flipX = movement.FacingDirection < 0;

            // los pies del hechicero (fila de abajo del cuadro de 32 px = 2 unidades) sobre los del gato
            float feet = bodyCol != null ? bodyCol.bounds.min.y : transform.position.y - 0.5f;
            float cx = bodyCol != null ? bodyCol.bounds.center.x : transform.position.x;
            sr.transform.position = new Vector3(cx, feet + 1f, transform.position.z);
        }
    }
}
