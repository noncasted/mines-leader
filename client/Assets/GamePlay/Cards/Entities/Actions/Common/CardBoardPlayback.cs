using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;

namespace GamePlay.Cards
{
    internal static class CardBoardPlayback
    {
        extension(IBoardCellsAnimator animator)
        {
            public async UniTask ShowTargets(
                IReadOnlyLifetime lifetime,
                Guid player,
                IReadOnlyList<Position> targets)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                if (targets.Count > 0)
                    await animator.PlayTargetAnimation(lifetime, player, targets);

                // A stopped cell animation can complete normally when the preview ends.
                lifetime.Token.ThrowIfCancellationRequested();
            }

            public async UniTask ShowReveal(
                IReadOnlyLifetime lifetime,
                Guid player,
                IReadOnlyList<Position> targets,
                IReadOnlyList<OpenedCell> opened)
            {
                await animator.ShowTargets(lifetime, player, targets);

                await animator.ShowCascade(lifetime, player, targets, opened);
            }

            public async UniTask<IReadOnlyList<OpenedCell>> ShowCascade(
                IReadOnlyLifetime lifetime,
                Guid player,
                IReadOnlyList<Position> targets,
                IReadOnlyList<OpenedCell> opened)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                // Only a cascade beyond the selected area needs a second wave. Neighbour counts update silently.
                var seen = new HashSet<Position>(targets);
                var positions = new List<Position>();
                var cascade = new List<OpenedCell>();

                foreach (var cell in opened)
                {
                    if (seen.Add(cell.Position) == false)
                        continue;

                    positions.Add(cell.Position);
                    cascade.Add(cell);
                }

                if (cascade.Count > 0)
                    await animator.PlayActionAnimation(lifetime, player, positions);

                lifetime.Token.ThrowIfCancellationRequested();
                return cascade;
            }

            public async UniTask ExplodeMines(
                IReadOnlyLifetime lifetime,
                Guid player,
                IReadOnlyList<Position> mines)
            {
                if (mines.Count == 0)
                    return;

                var explosions = new List<UniTask>(mines.Count);

                foreach (var position in mines)
                    explosions.Add(animator.ExplodeCell(player, position, CellExplosionType.Mine));

                await UniTask.WhenAll(explosions);
                lifetime.Token.ThrowIfCancellationRequested();
            }
        }
    }
}
