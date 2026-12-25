#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System.Collections.Generic;

namespace GamePlay.Agent
{
    // The live cell view as the agent tool game_inspect_cell returns it.
    public class CellInspect
    {
        public required int X { get; init; }
        public required int Y { get; init; }
        public required bool Exists { get; init; }
        public required string State { get; init; }
        public required bool Flagged { get; init; }
        public required int? MinesAround { get; init; }
        public required IReadOnlyList<string> Effects { get; init; }
        public required string Animator { get; init; }

        public static CellInspect Missing(int x, int y)
        {
            return new CellInspect
            {
                X = x,
                Y = y,
                Exists = false,
                State = string.Empty,
                Flagged = false,
                MinesAround = null,
                Effects = new List<string>(),
                Animator = null
            };
        }
    }
}
#endif
