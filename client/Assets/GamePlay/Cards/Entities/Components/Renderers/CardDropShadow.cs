using UnityEngine;

namespace GamePlay.Cards
{
    public interface ICardDropShadow
    {
        void Set(Vector2 position, float rotation, Vector2 scale, float alpha);
        void Hide();
    }

    public class CardDropShadow : ICardDropShadow
    {
        private static readonly Color ShadowColor = new(9f / 255f, 10f / 255f, 20f / 255f, 1f);

        public CardDropShadow(GameCardBindings bindings)
        {
            _transform = bindings.Shadow.Transform;
            _renderer = bindings.Shadow.SpriteRenderer;
            _renderer.enabled = false;
        }

        private readonly Transform _transform;
        private readonly SpriteRenderer _renderer;

        public void Set(Vector2 position, float rotation, Vector2 scale, float alpha)
        {
            _renderer.enabled = true;
            _transform.position = position;
            _transform.rotation = Quaternion.Euler(0f, 0f, rotation);
            _transform.localScale = scale;
            _renderer.color = new Color(ShadowColor.r, ShadowColor.g, ShadowColor.b, alpha);
        }

        public void Hide()
        {
            _renderer.enabled = false;
        }
    }
}
