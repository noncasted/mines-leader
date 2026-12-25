using System;
using Shared;

namespace GamePlay.Players
{
    public interface IGamePlayerInfo
    {
        Guid Id { get; }
        bool IsLocal { get; }
        CharacterType SelectedCharacter { get; }
    }

    public class GamePlayerInfo : IGamePlayerInfo
    {
        public required Guid Id { get; init; }
        public required bool IsLocal { get; init; }
        public required CharacterType SelectedCharacter { get; init; }
    }
}