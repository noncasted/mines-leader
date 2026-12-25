using Shared;
using UnityEngine;

namespace Meta
{
    public interface IGameModeDefinition
    {
        GameMatchType Type { get; }
        string Name { get; }
        string Description { get; }
        Sprite Image { get; }
    }

    public class GameModeDefinition : IGameModeDefinition
    {
        public required GameMatchType Type { get; init; }
        public required string Name { get; init; }
        public required string Description { get; init; }
        public required Sprite Image { get; init; }
    }
}