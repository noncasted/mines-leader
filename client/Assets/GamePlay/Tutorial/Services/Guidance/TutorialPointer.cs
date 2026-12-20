using GamePlay.Boards;
using GamePlay.Cards;
using Internal;
using UnityEngine;

namespace GamePlay.Tutorial
{
    // All targets and the players overlay share the same world-space camera.
    [DisallowMultipleComponent]
    public sealed class TutorialPointer : MonoBehaviour
    {
        [SerializeField] private RectTransform _board;
        [SerializeField] private RectTransform _frame;
        [SerializeField] private RectTransform _cell;
        [SerializeField] private RectTransform _clue;
        [SerializeField] private RectTransform _arrow;
        [SerializeField] private Vector2 _cardSize;
        [SerializeField] private float _travel;
        [SerializeField] private float _period;
        [SerializeField] private float _gap;
        [SerializeField] private float _cellArrowScale;

        public void Board(IReadOnlyLifetime lifetime, IUpdater updater)
        {
            Reveal(lifetime, _board);
            Point(lifetime, updater, _board);
        }

        public void Row(IReadOnlyLifetime lifetime, IUpdater updater, RectTransform row)
        {
            Reveal(lifetime, _frame);
            updater.RunPostUpdate(lifetime, _ => {
                var min = transform.InverseTransformPoint(row.TransformPoint(row.rect.min));
                var max = transform.InverseTransformPoint(row.TransformPoint(row.rect.max));
                _frame.localPosition = (min + max) / 2f;
                _frame.sizeDelta = max - min;
            });
            Point(lifetime, updater, _frame);
        }

        public void Card(IReadOnlyLifetime lifetime, IUpdater updater, ICardTransform card)
        {
            _frame.sizeDelta = _cardSize;
            Reveal(lifetime, _frame);
            updater.RunPostUpdate(lifetime, _ => {
                _frame.position = card.Position;
                _frame.sizeDelta = _cardSize * card.Scale;
            });
            Point(lifetime, updater, _frame);
        }

        public void Clue(IReadOnlyLifetime lifetime, IBoardCell clue)
        {
            _clue.position = clue.WorldPosition;
            Reveal(lifetime, _clue);
        }

        public void Cell(IReadOnlyLifetime lifetime, IUpdater updater, IBoardCell cell)
        {
            _cell.position = cell.WorldPosition;
            Reveal(lifetime, _cell);
            Point(lifetime, updater, _cell, true);
        }

        public void Menu(IReadOnlyLifetime lifetime, IUpdater updater, RectTransform button)
        {
            Point(lifetime, updater, button, true);
        }

        private void Point(IReadOnlyLifetime lifetime, IUpdater updater, RectTransform target, bool fromRight = false)
        {
            var time = 0f;
            var direction = fromRight ? 1f : -1f;
            var scale = target == _cell ? _cellArrowScale : 1f;
            _arrow.localScale = new Vector3(-direction * scale, scale, 1);
            Reveal(lifetime, _arrow);
            updater.RunPostUpdate(lifetime, delta => {
                time += delta;
                var bob = _travel * (1f + Mathf.Cos(time * 2f * Mathf.PI / _period)) / 2f;
                var distance = target.rect.width / 2f + (_gap + bob) * scale;
                _arrow.localPosition = target.localPosition + Vector3.right * (distance * direction);
            });
        }

        private static void Reveal(IReadOnlyLifetime lifetime, RectTransform element)
        {
            element.gameObject.SetActive(true);
            lifetime.Listen(() => element.gameObject.SetActive(false));
        }
    }
}
