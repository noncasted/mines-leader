using System;
using Cysharp.Threading.Tasks;
using GamePlay.Players;
using Internal;
using Shared;

namespace GamePlay.Tutorial
{
    public sealed class TutorialPlayerFactory
    {
        public TutorialPlayerFactory(
            IEntityScopeLoader loader,
            IContainer parent,
            LocalPlayerView local,
            RemotePlayerView remote)
        {
            _loader = loader;
            _parent = parent;
            _local = local;
            _remote = remote;
        }

        private readonly IEntityScopeLoader _loader;
        private readonly IContainer _parent;
        private readonly LocalPlayerView _local;
        private readonly RemotePlayerView _remote;

        public async UniTask<IGamePlayer> Create(IReadOnlyLifetime lifetime)
        {
            var scope = await _loader.Load(lifetime, _parent, _local, Build);
            var player = scope.Get<IGamePlayer>();
            player.Board.Setup(true);
            return player;

            [ContainerScopeParent(typeof(TutorialScopeExtensions), nameof(TutorialScopeExtensions.Construct))]
            void Build(IEntityBuilder builder)
            {
                builder.AddPlayerComponents();
                builder.RegisterInstance(new GamePlayerInfo
                {
                    Id = Guid.NewGuid(),
                    IsLocal = true,
                    SelectedCharacter = CharacterType.BOMJ
                })
                       .As<IGamePlayerInfo>();
                builder.Register<GamePlayer>()
                       .As<IGamePlayer>();
            }
        }

        public async UniTask<IGamePlayer> CreateOpponent(IReadOnlyLifetime lifetime)
        {
            _remote.gameObject.SetActive(true);
            var scope = await _loader.Load(lifetime, _parent, _remote, Build);
            var player = scope.Get<IGamePlayer>();
            player.Board.Setup(false);
            _remote.gameObject.SetActive(false);
            return player;

            [ContainerScopeParent(typeof(TutorialScopeExtensions), nameof(TutorialScopeExtensions.Construct))]
            void Build(IEntityBuilder builder)
            {
                builder.AddPlayerComponents();
                builder.RegisterInstance(new GamePlayerInfo
                {
                    Id = Guid.NewGuid(),
                    IsLocal = false,
                    SelectedCharacter = CharacterType.BIBA
                })
                       .As<IGamePlayerInfo>();
                builder.Register<GamePlayer>()
                       .As<IGamePlayer>();
            }
        }
    }
}
