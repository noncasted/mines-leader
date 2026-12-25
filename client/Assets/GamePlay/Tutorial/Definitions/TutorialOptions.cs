using System.Collections.Generic;
using Shared;

namespace GamePlay.Tutorial
{
    public static class TutorialOptions
    {
        public const int Width = 16;
        public const int Height = 16;
        public const int Health = 3;

        public static Position Opening => new(4, 4);
        public static Position MineClue => new(2, 6);
        public static Position Mine => new(3, 7);
        public static Position SafeClue => new(2, 7);
        public static Position SafeNeighbour => new(3, 8);
        public static Position Bloodhound => new(11, 11);
        public static Position ZipZap => new(5, 13);
        public static Position OpponentOpening => new(4, 4);
        public static Position OpponentFlag => new(3, 7);
        public static Position OpponentSecondMove => new(3, 8);
        public static Position TrebuchetTarget => new(4, 4);

        public static IReadOnlyList<Position> Mines { get; } = new Position[]
        {
            new(7, 0), new(10, 0), new(12, 0),
            new(0, 1), new(5, 1),
            new(1, 2), new(6, 2), new(8, 2), new(11, 2), new(13, 2),
            new(7, 4), new(10, 4), new(12, 4),
            new(7, 5), new(8, 5),
            new(5, 6), new(10, 6), new(12, 6),
            Mine, new(6, 7), new(12, 7),
            new(5, 8), new(9, 8), new(14, 8),
            new(1, 9), new(5, 9), new(8, 9), new(9, 9),
            new(4, 10), new(11, 10),
            new(2, 11), new(4, 11), Bloodhound,
            new(3, 13), new(4, 13), ZipZap, new(14, 13),
            new(0, 14), new(6, 14),
            new(2, 15), new(5, 15)
        };
    }
}
