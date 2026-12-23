using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class OpponentFlagReshuffleTimeline
    {
        public const int UnflagFrame = 6;
        public const int FlagFrame = 16;
        public const int EndFrame = 26;

        public OpponentFlagReshuffleTimeline(
            IBoard board,
            IBoardCellsAnimator animator,
            CardActionSnapshot.OpponentFlagReshuffle payload)
        {
            _animator = animator;
            _payload = payload;

            IReadOnlyList<Position> boundsSource = payload.TargetCells.Count > 0
                ? payload.TargetCells
                : (payload.UnflaggedCells.Count > 0 ? payload.UnflaggedCells : payload.FlaggedCells);

            if (boundsSource.Count == 0)
            {
                CellSize = 1f;
                TwisterScale = 1f;
                End = 0;
                return;
            }

            var minX = float.MaxValue;
            var maxX = float.MinValue;
            var minY = float.MaxValue;
            var maxY = float.MinValue;

            foreach (var position in boundsSource)
            {
                var w = board.GetSyncedCell(payload.TargetPlayer, position).WorldPosition;
                if (w.x < minX) minX = w.x;
                if (w.x > maxX) maxX = w.x;
                if (w.y < minY) minY = w.y;
                if (w.y > maxY) maxY = w.y;
            }

            CellSize = ResolveCellSize(board, boundsSource);
            CenterWorld = new Vector2((minX + maxX) * 0.5f, (minY + maxY) * 0.5f);
            var span = Math.Max(maxX - minX, maxY - minY) + CellSize;
            TwisterScale = Mathf.Clamp(span / (CellSize * 3.5f), 0.75f, 1.55f);
            End = EndFrame;
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.OpponentFlagReshuffle _payload;
        private bool _unflagged;
        private bool _flagged;

        public Vector2 CenterWorld { get; }
        public float CellSize { get; }
        public float TwisterScale { get; }
        public int End { get; }

        public UniTask Select(IReadOnlyLifetime lifetime)
        {
            var targets = _payload.UnflaggedCells.Count == 0
                ? _payload.TargetCells
                : _payload.UnflaggedCells;

            return _animator.ShowTargets(lifetime, _payload.TargetPlayer, targets);
        }

        public void Advance(IReadOnlyLifetime lifetime, int frame)
        {
            lifetime.Token.ThrowIfCancellationRequested();

            if (_unflagged == false && frame >= UnflagFrame)
            {
                _unflagged = true;

                foreach (var position in _payload.UnflaggedCells)
                    _animator.UnflagCell(_payload.TargetPlayer, position);
            }

            if (_flagged == false && frame >= FlagFrame)
            {
                _flagged = true;

                foreach (var position in _payload.FlaggedCells)
                    _animator.FlagCell(_payload.TargetPlayer, position);
            }
        }

        public async UniTask Finish(IReadOnlyLifetime lifetime)
        {
            Advance(lifetime, EndFrame);
            await _animator.OpenCells(lifetime, _payload.TargetPlayer, _payload.UpdatedFreeCells);
            lifetime.Token.ThrowIfCancellationRequested();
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
