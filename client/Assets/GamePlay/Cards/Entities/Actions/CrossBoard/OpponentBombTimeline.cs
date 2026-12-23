using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class OpponentBombTimeline
    {
        public const int ImpactFrame = 10;
        public const int EndFrame = 22;

        public OpponentBombTimeline(
            IBoard board,
            IBoardCellsAnimator animator,
            CardActionSnapshot.OpponentBomb payload)
        {
            _animator = animator;
            _payload = payload;

            if (payload.TargetCells.Count == 0)
            {
                CellSize = 1f;
                End = 0;
                return;
            }

            var targetPosition = payload.TargetCells[0];
            TargetCell = board.GetSyncedCell(payload.TargetPlayer, targetPosition);
            TargetWorld = TargetCell.WorldPosition;
            CellSize = ResolveCellSize(board, targetPosition);
            IsMine = payload.ExplodedCells.Count > 0;

            if (IsMine == false)
            {
                foreach (var opened in payload.OpenedCells)
                {
                    if (opened.Position == targetPosition)
                    {
                        DirectOpens = true;
                        DirectMinesAround = opened.MinesAround;
                        break;
                    }
                }
            }

            End = EndFrame;
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.OpponentBomb _payload;
        private bool _impacted;
        private bool _hasExplosion;
        private UniTask _explosionTask;

        public IBoardCell TargetCell { get; }
        public Vector2 TargetWorld { get; }
        public float CellSize { get; }
        public bool IsMine { get; }
        public bool DirectOpens { get; }
        public int DirectMinesAround { get; }
        public int End { get; }

        public UniTask Select(IReadOnlyLifetime lifetime)
        {
            return _animator.ShowTargets(lifetime, _payload.TargetPlayer, _payload.TargetCells);
        }

        public void Advance(IReadOnlyLifetime lifetime, int frame)
        {
            lifetime.Token.ThrowIfCancellationRequested();

            if (_impacted || frame < ImpactFrame || End == 0)
                return;

            _impacted = true;

            if (IsMine)
            {
                _hasExplosion = true;
                _explosionTask = _animator.ExplodeMines(lifetime, _payload.TargetPlayer, _payload.ExplodedCells);
            }
            else if (DirectOpens)
            {
                TargetCell.EnsureFree(animate: true).OnMinesUpdated(DirectMinesAround);
            }
        }

        public async UniTask Finish(IReadOnlyLifetime lifetime)
        {
            lifetime.Token.ThrowIfCancellationRequested();

            if (_impacted == false && End > 0)
                Advance(lifetime, ImpactFrame);

            if (_hasExplosion)
                await _explosionTask;

            var player = _payload.TargetPlayer;
            await _animator.ShowCascade(lifetime, player, _payload.TargetCells, _payload.OpenedCells);
            await _animator.OpenCells(lifetime, player, _payload.UpdatedFreeCells);
            lifetime.Token.ThrowIfCancellationRequested();
        }

        private static float ResolveCellSize(IBoard board, Position origin)
        {
            var center = board.Cells[new Vector2Int(origin.x, origin.y)].WorldPosition;

            foreach (var offset in new[] { Vector2Int.right, Vector2Int.left, Vector2Int.up, Vector2Int.down })
            {
                var neighbour = new Vector2Int(origin.x + offset.x, origin.y + offset.y);

                if (board.Cells.TryGetValue(neighbour, out var cell))
                    return Vector2.Distance(center, cell.WorldPosition);
            }

            return 1f;
        }
    }
}
