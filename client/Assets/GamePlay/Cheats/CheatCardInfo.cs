#if UNITY_EDITOR || DEVELOPMENT_BUILD
using UnityEngine;

namespace GamePlay.Cheats
{
    public readonly struct CheatCardInfo
    {
        public required int TypeId { get; init; }
        public required string Name { get; init; }
        public required Sprite Icon { get; init; }
    }
}
#endif
