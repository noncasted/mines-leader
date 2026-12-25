using Cysharp.Threading.Tasks;
using GamePlay.Boards.Effects;
using Internal;
using UnityEngine;

namespace GamePlay.Boards
{
    public interface IBoardCell
    {
        Vector2Int BoardPosition { get; }
        Vector2 WorldPosition { get; }

        IViewableProperty<ICellState> State { get; }
        IBoard Source { get; }
        ICellSelectionView Selection { get; }
        ICellVisuals Visuals { get; }
        ICellEffectsState Effects { get; }
        IViewableDelegate<CellExplosionType> OnExploded { get; }

        // The kind of the animation the cell plays now, null when it is idle.
        string PlayingAnimation { get; }

        ICellTakenState EnsureTaken();
        ICellFreeState EnsureFree(bool animate = true);
        UniTask Explode(CellExplosionType type);
    }

    public enum CellExplosionType
    {
        Mine,
        ZipZap
    }

    public static class BoardCellExtensions
    {
        extension(IBoardCell cell)
        {
            public bool IsTaken()
            {
                return cell.State.Value.Status == CellStatus.Taken;
            }

            public bool IsFree()
            {
                return cell.State.Value.Status == CellStatus.Free;
            }

            public bool HasFlag()
            {
                if (cell.State.Value.Status == CellStatus.Free)
                    return false;

                var state = cell.EnsureTaken();
                return state.IsFlagged.Value;
            }
        }
    }
}