using UnityEngine;

namespace GamePlay.Players.Resource
{
    public class PlayerResourceOptions
    {
        public required Sprite LargeBaseFull { get; init; }
        public required Sprite LargeBaseEmpty { get; init; }
        public required Sprite LargeAdditionalFull { get; init; }
        public required Sprite LargeAdditionalEmpty { get; init; }
        public required Sprite SmallBaseFull { get; init; }
        public required Sprite SmallBaseEmpty { get; init; }
        public required Sprite SmallAdditionalFull { get; init; }
        public required Sprite SmallAdditionalEmpty { get; init; }
    }
}