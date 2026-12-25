using System;
using System.Collections.Generic;
using Shared;
using Internal;
using UnityEngine;

namespace Meta
{
    [Serializable]
    public class GameModeInfoPayload
    {
        public string type;
        public string name;
        public string description;
    }

    [Serializable]
    public class GameModesInfoPayload
    {
        public GameModeInfoPayload[] modes;
    }

    public interface IGameModesRegistry
    {
        IReadOnlyDictionary<GameMatchType, IGameModeDefinition> Entries { get; }
    }

    public class GameModesRegistry : IGameModesRegistry, IMetaRegistry
    {
        private readonly Dictionary<GameMatchType, IGameModeDefinition> _modes = new();

        public IReadOnlyDictionary<GameMatchType, IGameModeDefinition> Entries => _modes;

        public void Initialize()
        {
#pragma warning disable FWR013 // Static JSON config loaded from Resources
            var textAsset = Resources.Load<TextAsset>("game-modes-info");
#pragma warning restore FWR013
            var payload = JsonUtility.FromJson<GameModesInfoPayload>(textAsset.text);

            foreach (var entry in payload.modes)
            {
                var type = (GameMatchType)Enum.Parse(typeof(GameMatchType), entry.type);
                var definition = new GameModeDefinition
                {
                    Type = type,
                    Name = entry.name,
                    Description = entry.description,
                    Image = TypeToSprite(type)
                };
                _modes[type] = definition;
            }
        }

        private Sprite TypeToSprite(GameMatchType type)
        {
            return type switch
            {
                GameMatchType.TimeLimited => Sprites.MenuPlay.ModeTimeLimited,
                GameMatchType.LastManStanding => Sprites.MenuPlay.ModeLastManStanding,
                _ => throw new ArgumentOutOfRangeException(nameof(type), type, null)
            };
        }
    }
}