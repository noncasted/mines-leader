using Shared;
using UnityEngine;

namespace Meta
{
    public interface ICardDefinition
    {
        CardType Type { get; }
        CardGroup Group { get; }
        string Name { get; }
        string Description { get; }
        Sprite Image { get; }
    }

    public class CardDefinition : ICardDefinition
    {
        public required CardType Type { get; init; }
        public required CardGroup Group { get; init; }
        public required string Name { get; init; }
        public required string Description { get; init; }
        public required Sprite Image { get; init; }
    }
}