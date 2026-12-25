using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Loop;
using Internal;
using Meta;
using Shared;
using UnityEngine;

namespace GamePlay.Players
{
    public class GamePlayerFactory : IScopeSetup
    {
        public GamePlayerFactory(
            INetworkEntityFactory entityFactory,
            IEntityScopeLoader entityScopeLoader,
            IGameContext gameContext,
            IContainer parentScope,
            LocalPlayerView local,
            RemotePlayerView remote,
            ICampaign campaign,
            OpponentUIBindings opponentUi)
        {
            _entityFactory = entityFactory;
            _entityScopeLoader = entityScopeLoader;
            _gameContext = gameContext;
            _parentScope = parentScope;
            _local = local;
            _remote = remote;
            _campaign = campaign;
            _opponentUi = opponentUi;
        }

        private readonly INetworkEntityFactory _entityFactory;
        private readonly IEntityScopeLoader _entityScopeLoader;
        private readonly IGameContext _gameContext;
        private readonly IContainer _parentScope;
        private readonly LocalPlayerView _local;
        private readonly RemotePlayerView _remote;
        private readonly ICampaign _campaign;
        private readonly OpponentUIBindings _opponentUi;

        public void OnSetup(IReadOnlyLifetime lifetime)
        {
            _entityFactory.ListenRemote<PlayerCreatePayload>(lifetime, OnReceived);
        }

        private async UniTask<INetworkEntity> OnReceived(IReadOnlyLifetime lifetime, RemoteEntityData data)
        {
            var payload = (PlayerCreatePayload)data.Payload;

            IEntityScopeResult loadResult;
            if (data.Owner.IsLocal == true)
            {
                loadResult = await _entityScopeLoader.Load(lifetime, _parentScope, _local, Build);
            }
            else
            {
                loadResult = await _entityScopeLoader.Load(lifetime, _parentScope, _remote, Build);
                ApplyCampaignOpponentPortrait(payload);
            }

            var player = loadResult.Get<IGamePlayer>();
            var board = loadResult.Get<IBoard>();
            board.Setup(data.Owner.IsLocal);

            loadResult.FillProperties(data);

            _gameContext.AddPlayer(player);

            return loadResult.Get<INetworkEntity>();

            [ContainerScopeParent(typeof(GamePlayScopeExtensions), nameof(GamePlayScopeExtensions.Construct))]
            void Build(IEntityBuilder builder)
            {
                builder.AddRemoteEntity(data);

                builder
                    .AddPlayerComponents()
                    .AddPlayerRoot(data.Owner, payload.SelectedCharacter);
            }
        }

        private void ApplyCampaignOpponentPortrait(PlayerCreatePayload payload)
        {
            if (_campaign.ShouldReopenOnMenuReturn == false)
                return;

            var stage = _campaign.GetStage(_campaign.LastPlayedStageId);
            if (stage == null || stage.OpponentName != payload.Name)
                return;

            var portrait = Resources.Load<Sprite>($"Campaign/Portraits/{stage.PortraitKey}");
            if (portrait == null)
                return;

            var image = _opponentUi.Portrait.Image;
            image.sprite = portrait;
            image.preserveAspect = true;
        }
    }
}
