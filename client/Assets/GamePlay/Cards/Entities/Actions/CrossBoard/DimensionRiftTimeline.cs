using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class DimensionRiftTimeline
    {
        public const int SwapFrame = 14;
        public const int EndFrame = 28;

        public DimensionRiftTimeline(
            IBoard ownerBoard,
            IBoard targetBoard,
            IBoardCellsAnimator animator,
            CardActionSnapshot.DimensionRift payload)
        {
            _animator = animator;
            _payload = payload;

            if (payload.TargetCells.Count == 0)
            {
                VortexScale = 1f;
                End = 0;
                return;
            }

            OwnerCenterWorld = ResolveCenter(ownerBoard, payload.OwnerPlayer, payload.TargetCells, out var span);
            TargetCenterWorld = ResolveCenter(targetBoard, payload.TargetPlayer, payload.TargetCells, out _);
            var cellSize = ResolveCellSize(targetBoard, payload.TargetCells);
            VortexScale = Mathf.Clamp((span + cellSize) / (cellSize * 3.5f), 0.75f, 1.55f);
            End = EndFrame;
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.DimensionRift _payload;
        private bool _swapped;
        private bool _hasOpenTask;
        private UniTask _openTask;

        public Vector2 OwnerCenterWorld { get; }
        public Vector2 TargetCenterWorld { get; }
        public float VortexScale { get; }
        public int End { get; }

        public UniTask Select(IReadOnlyLifetime lifetime)
        {
            if (_payload.TargetCells.Count == 0)
                return UniTask.CompletedTask;

            return UniTask.WhenAll(
                _animator.ShowTargets(lifetime, _payload.TargetPlayer, _payload.TargetCells),
                _animator.ShowTargets(lifetime, _payload.OwnerPlayer, _payload.TargetCells));
        }

        public void Advance(IReadOnlyLifetime lifetime, int frame)
        {
            lifetime.Token.ThrowIfCancellationRequested();

            if (_swapped || frame < SwapFrame || End == 0)
                return;

            _swapped = true;

            ApplyInstant(
                _payload.OwnerPlayer,
                _payload.OwnerTakenCells,
                _payload.OwnerUnflaggedCells,
                _payload.OwnerFlaggedCells);

            ApplyInstant(
                _payload.TargetPlayer,
                _payload.TargetTakenCells,
                _payload.TargetUnflaggedCells,
                _payload.TargetFlaggedCells);

            _hasOpenTask = true;
            _openTask = UniTask.WhenAll(
                _animator.OpenCells(lifetime, _payload.OwnerPlayer, _payload.OwnerOpenedCells),
                _animator.OpenCells(lifetime, _payload.TargetPlayer, _payload.TargetOpenedCells));
        }

        public async UniTask Finish(IReadOnlyLifetime lifetime)
        {
            lifetime.Token.ThrowIfCancellationRequested();

            if (_swapped == false && End > 0)
                Advance(lifetime, SwapFrame);

            if (_hasOpenTask)
                await _openTask;

            await UniTask.WhenAll(
                _animator.OpenCells(lifetime, _payload.OwnerPlayer, _payload.OwnerUpdatedFreeCells),
                _animator.OpenCells(lifetime, _payload.TargetPlayer, _payload.TargetUpdatedFreeCells));

            lifetime.Token.ThrowIfCancellationRequested();
        }

        private void ApplyInstant(
            Guid player,
            IReadOnlyList<Position> taken,
            IReadOnlyList<Position> unflagged,
            IReadOnlyList<Position> flagged)
        {
            foreach (var position in taken)
                _animator.EnsureTaken(player, position);

            foreach (var position in unflagged)
                _animator.UnflagCell(player, position);

            foreach (var position in flagged)
                _animator.FlagCell(player, position);
        }

        private static Vector2 ResolveCenter(
            IBoard board,
            Guid player,
            IReadOnlyList<Position> positions,
            out float span)
        {
            var minX = float.MaxValue;
            var maxX = float.MinValue;
            var minY = float.MaxValue;
            var maxY = float.MinValue;

            foreach (var position in positions)
            {
                var w = board.GetSyncedCell(player, position).WorldPosition;
                if (w.x < minX) minX = w.x;
                if (w.x > maxX) maxX = w.x;
                if (w.y < minY) minY = w.y;
                if (w.y > maxY) maxY = w.y;
            }

            span = Math.Max(maxX - minX, maxY - minY);
            return new Vector2((minX + maxX) * 0.5f, (minY + maxY) * 0.5f);
        }

        private static float ResolveCellSize(IBoard board, IReadOnlyList<Position> cells)
        {
            for (var i = 1; i < cells.Count; i++)
            {
                var dx = Math.Abs(cells[i].x - cells[0].x);
                var dy = Math.Abs(cells[i].y - cells[0].y);
                var gridDist = Mathf.Sqrt(dx * dx + dy * dy);

                if (gridDist > 0.01f)
                {
                    var a = board.Cells[new Vector2Int(cells[0].x, cells[0].y)].WorldPosition;
                    var b = board.Cells[new Vector2Int(cells[i].x, cells[i].y)].WorldPosition;
                    return Vector2.Distance(a, b) / gridDist;
                }
            }

            return 1f;
        }
    }
}
