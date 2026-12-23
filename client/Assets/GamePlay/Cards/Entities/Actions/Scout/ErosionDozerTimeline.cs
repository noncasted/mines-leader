using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;

namespace GamePlay.Cards
{
    // The selection and the cascade use the board's clock. Only the soil motion uses 50 fps frames.
    public sealed class ErosionDozerTimeline
    {
        public ErosionDozerTimeline(IBoard board, IBoardCellsAnimator animator, CardActionSnapshot.ErosionDozer payload)
        {
            _animator = animator;
            _payload = payload;

            var mines = new HashSet<Position>(payload.ExplodedCells);

            foreach (var position in payload.TargetCells)
            {
                var cell = board.GetSyncedCell(payload.TargetPlayer, position);
                var explodes = mines.Contains(position);

                if (explodes)
                    _mines.Add((cell, Start(_targets.Count)));

                _targets.Add((cell, explodes));
            }

            var opened = new HashSet<Position>();

            foreach (var cell in payload.OpenedCells)
                opened.Add(cell.Position);

            foreach (var update in payload.UpdatedFreeCells)
            {
                if (opened.Contains(update.Position))
                    continue;

                var cell = board.GetSyncedCell(payload.TargetPlayer, update.Position);

                if (((ICellFreeState)cell.State.Value).MinesAround.Value != update.MinesAround)
                    _changes.Add((cell, update.MinesAround));
            }
        }

        public const int SoilFrames = 29;
        public const int MineFrames = 5;

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.ErosionDozer _payload;
        private readonly List<(IBoardCell Cell, bool Explodes)> _targets = new();
        private readonly List<(IBoardCell Cell, int Start)> _mines = new();
        private readonly List<(IBoardCell Cell, int Count)> _changes = new();
        private int _next;

        public IReadOnlyList<(IBoardCell Cell, bool Explodes)> Targets => _targets;
        public IReadOnlyList<(IBoardCell Cell, int Start)> Mines => _mines;
        public IReadOnlyList<(IBoardCell Cell, int Count)> Changes => _changes;
        public int Detonation => Start(_targets.Count - 1) + 16;
        public int End => Start(_targets.Count - 1) + SoilFrames;

        public int Start(int index) => index * 5;

        public UniTask Select(IReadOnlyLifetime lifetime)
        {
            return _animator.ShowTargets(lifetime, _payload.TargetPlayer, _payload.TargetCells);
        }

        // A mine remains taken under an open-tile overlay until the standard explosion opens it.
        public void Advance(IReadOnlyLifetime lifetime, int frame)
        {
            lifetime.Token.ThrowIfCancellationRequested();

            while (_next < _targets.Count && Start(_next) <= frame)
            {
                var target = _targets[_next++];
                if (target.Explodes == false)
                    target.Cell.EnsureFree(animate: false);
            }
        }

        public UniTask Explode(IReadOnlyLifetime lifetime)
        {
            lifetime.Token.ThrowIfCancellationRequested();
            return _animator.ExplodeMines(lifetime, _payload.TargetPlayer, _payload.ExplodedCells);
        }

        public async UniTask Reveal(IReadOnlyLifetime lifetime)
        {
            var player = _payload.TargetPlayer;
            await _animator.ShowCascade(lifetime, player, _payload.TargetCells, _payload.OpenedCells);
            await _animator.OpenCells(lifetime, player, _payload.UpdatedFreeCells);
            lifetime.Token.ThrowIfCancellationRequested();
        }
    }
}
