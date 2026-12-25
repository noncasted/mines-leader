using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using Global.Cameras;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    public interface IHandPositions
    {
        void AddCard(IReadOnlyLifetime lifetime, ICard card);
        ICardPositionHandle GetPositionHandle(ICard card);
    }

    [DisallowMultipleComponent]
    public class HandPositions : MonoBehaviour, IHandPositions, IUpdatable, IScopeSetup
    {
        [SerializeField] private HandPositionsOptions _options;
        [SerializeField] private Transform _center;
        [SerializeField] private List<Handle> _handles = new();

        private IUpdater _updater;
        private ICurrentCamera _camera;

        private readonly Dictionary<ICard, Handle> _cardToHandle = new();

        [Inject]
        internal void Construct(IUpdater updater, ICurrentCamera camera)
        {
            _updater = updater;
            _camera = camera;
        }

        public void OnSetup(IReadOnlyLifetime lifetime)
        {
            _updater.Add(lifetime, this);
        }

        public void AddCard(IReadOnlyLifetime lifetime, ICard card)
        {
            var handle = new Handle(card.Transform);
            _handles.Add(handle);
            _cardToHandle.Add(card, handle);

            lifetime.Listen(() => {
                _handles.Remove(handle);
                _cardToHandle.Remove(card);
            });
        }

        public ICardPositionHandle GetPositionHandle(ICard card)
        {
            return _cardToHandle[card];
        }

        public void OnUpdate(float delta)
        {
            var handles = CollectionsMarshal.AsSpan(_handles);

            UpdateEvaluation(handles);
            UpdateWeight(handles);
            UpdatePositions(handles);
            UpdateRenderOrder(handles);

            void UpdateEvaluation(Span<Handle> items)
            {
                for (var i = 0; i < items.Length; i++)
                {
                    var handle = items[i];

                    if (items.Length == 1)
                    {
                        handle.Evaluation = 0.5f;
                        continue;
                    }

                    var rawEvaluation = i / (float)(items.Length - 1);
                    var evaluation = _options.EvaluationCurve.Evaluate(rawEvaluation);
                    handle.Evaluation = Mathf.Lerp(handle.Evaluation, evaluation, _options.MoveSpeed * delta);
                }
            }

            void UpdateWeight(Span<Handle> items)
            {
                foreach (var handle in items)
                    handle.Weight = handle.Evaluation;

                for (var i = 0; i < items.Length; i++)
                {
                    var startHandle = items[i];
                    var cardForce = startHandle.Force;

                    for (var l = i - 1; l >= 0; l--)
                        CalculateWeight(items, l, i, cardForce);

                    for (var r = i + 1; r < items.Length; r++)
                        CalculateWeight(items, r, i, cardForce);
                }
            }

            void CalculateWeight(Span<Handle> items, int index, int sourceIndex, float cardForce)
            {
                var handle = items[index];
                var forceEvaluation = _options.ForceCurve.Evaluate(handle.Evaluation);
                var resultForce = forceEvaluation * cardForce;
                var weight = handle.Weight;

                if (index < sourceIndex)
                    weight -= resultForce;
                else
                    weight += resultForce;

                handle.Weight = weight;
            }

            void UpdatePositions(Span<Handle> items)
            {
                var center = (Vector2)_center.position;
                var length = items.Length * _options.XSizeCurve.Evaluate(items.Length) * _options.CardXSize;
                length = Mathf.Min(length, GetMaxLength(center));

                var start = new Vector2(center.x - length / 2f, center.y);

                foreach (var handle in items)
                {
                    var xEvaluation = _options.XCurve.Evaluate(handle.Weight);
                    var yEvaluation = _options.YCurve.Evaluate(handle.Weight);

                    var position = start + new Vector2(xEvaluation * length, yEvaluation * _options.Magnitude);
                    handle.Position = Vector2.Lerp(handle.Position, position, _options.MoveSpeed * delta);

                    var rotationEvaluation = _options.RotationCurve.Evaluate(handle.Weight);
                    var addAngle = _options.AngleRange * rotationEvaluation;
                    handle.Rotation = Mathf.Lerp(handle.Rotation, addAngle, _options.MoveSpeed * delta);
                }
            }

            void UpdateRenderOrder(Span<Handle> items)
            {
                for (var i = 0; i < items.Length; i++)
                    items[i].RenderOrder = i;
            }
        }

        private float GetMaxLength(Vector2 center)
        {
            var maxLength = _options.MaxWidth > 0f ? _options.MaxWidth : float.PositiveInfinity;

            if (_options.ClampToScreen == false)
                return maxLength;

            var camera = _camera?.Current;

            if (camera == null || camera.orthographic == false)
                return maxLength;

            var cameraX = camera.transform.position.x;
            var halfViewWidth = camera.orthographicSize * camera.aspect;

            var toLeftEdge = center.x - (cameraX - halfViewWidth);
            var toRightEdge = cameraX + halfViewWidth - center.x;

            var halfLength = Mathf.Min(toLeftEdge, toRightEdge)
                             - _options.ScreenPadding
                             - _options.CardXSize / 2f;

            return Mathf.Min(maxLength, Mathf.Max(0f, halfLength * 2f));
        }

        [Serializable]
        public class Handle : ICardPositionHandle
        {
            public Handle(ICardTransform transform)
            {
                Transform = transform;
            }

            public ICardTransform Transform { get; }

            [SerializeField] public float Evaluation;
            [SerializeField] public float Weight;

            [SerializeField] public Vector2 Position;
            [SerializeField] public float Rotation;
            [SerializeField] public int RenderOrder;

            public Vector2 SupposedPosition => Position;
            public float SupposedRotation => Rotation;
            public int SupposedRenderOrder => RenderOrder;
            public float Force => Transform.HandForce;
        }
    }
}