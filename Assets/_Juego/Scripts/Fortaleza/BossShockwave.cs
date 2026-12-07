using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Onda de choque del golpe al piso de la Forma Verdadera: corre pegada al suelo hasta un muro o un foso.
    /// Hay que saltarla.
    /// </summary>
    public class BossShockwave : MonoBehaviour
    {
        VillainBoss boss;
        SpriteRenderer sr;
        float dirX;
        float speed;
        float age;
        bool fading;
        float fadeTimer;

        const float Width = 1.4f;
        const float Height = 1.05f;

        public static BossShockwave Spawn(VillainBoss owner, Vector2 floorPoint, float dirX, float speed)
        {
            var go = new GameObject("Onda_De_Choque");
            go.layer = 2;
            go.transform.position = new Vector3(floorPoint.x, floorPoint.y, 0f);
            var w = go.AddComponent<BossShockwave>();
            w.boss = owner;
            w.dirX = Mathf.Sign(dirX);
            w.speed = speed;
            var child = new GameObject("Sprite");
            child.transform.SetParent(go.transform, false);
            child.transform.localPosition = new Vector3(0f, Height * 0.5f, 0f);
            child.transform.localScale = new Vector3(Width * w.dirX, Height, 1f);
            w.sr = child.AddComponent<SpriteRenderer>();
            w.sr.sortingOrder = 15;
            if (owner != null && owner.spriteRenderer != null) w.sr.sharedMaterial = owner.spriteRenderer.sharedMaterial;
            return w;
        }

        void Update()
        {
            float dt = Time.deltaTime;
            age += dt;
            if (boss != null && sr != null)
            {
                Sprite sp = HazardUtil.Loop(boss.waveFrames, age, 0.07f);
                if (sp != null) sr.sprite = sp;
            }
            if (fading)
            {
                fadeTimer += dt;
                if (sr != null) sr.color = new Color(1f, 1f, 1f, 1f - fadeTimer / 0.25f);
                if (fadeTimer >= 0.25f) Destroy(gameObject);
                return;
            }

            Vector2 p = transform.position;
            Vector2 next = p + new Vector2(dirX * speed * dt, 0f);
            // muro enfrente o piso que se acaba (foso de lava): se deshace
            bool wall = Physics2D.Raycast(p + new Vector2(0f, 0.5f), new Vector2(dirX, 0f), Width * 0.5f + speed * dt, HazardUtil.CrawlMask).collider != null;
            bool floor = Physics2D.Raycast(next + new Vector2(dirX * Width * 0.3f, 0.2f), Vector2.down, 0.5f, HazardUtil.SolidMask).collider != null;
            if (wall || !floor || age > 4f) { fading = true; return; }
            transform.position = new Vector3(next.x, next.y, 0f);

            Rect r = new Rect(next.x - Width * 0.4f, next.y, Width * 0.8f, Height * 0.8f);
            if (HazardUtil.RectHitsPlayer(r, 0f))
            {
                PlayerDeathHandler pl = HazardUtil.LivePlayer;
                if (pl != null) pl.Die();
            }
        }

        public void Vanish()
        {
            fading = true;
        }
    }
}
