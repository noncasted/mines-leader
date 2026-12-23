using System;
using Cysharp.Threading.Tasks;
using GamePlay.Cards;
using GamePlay.Loop;
using Global.Audio;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Services
{
    public class CardAddSnapshotHandler : ISnapshotHandler<PlayerSnapshotRecord.CardAdd>
    {
        public CardAddSnapshotHandler(
            IReadOnlyLifetime lifetime,
            IGameContext gameContext,
            CardFactory cardFactory,
            IReceivedSnapshots snapshots,
            ICardResourceFloatingText floatingText,
            IAudioPlayer audioPlayer,
            ILog<CardAddSnapshotHandler> log)
        {
            _log = log;
            _lifetime = lifetime;
            _gameContext = gameContext;
            _cardFactory = cardFactory;
            _floatingText = floatingText;
            snapshots.Received.Advise(lifetime, _draws.Observe);
            _audioPlayer = audioPlayer;
        }

        private readonly ILog _log;
        private readonly IReadOnlyLifetime _lifetime;
        private readonly IGameContext _gameContext;
        private readonly CardFactory _cardFactory;
        private readonly ICardResourceFloatingText _floatingText;
        private readonly CardActionDraws _draws = new();
        private readonly IAudioPlayer _audioPlayer;

        public async UniTask Handle(PlayerSnapshotRecord.CardAdd record)
        {
            var player = _gameContext.GetPlayer(record.PlayerId);
            var isLocal = player == _gameContext.Self;

            if (record.IsStash == true)
            {
                _log.Debug("Handling stash add snapshot for player {PlayerId}, card {CardId}, type {Type}",
                    record.PlayerId, record.CardId, record.Type);
                return;
            }

            _log.Debug("Handling card add snapshot for player {PlayerId}, card {CardId}, type {Type}",
                record.PlayerId, record.CardId, record.Type);
            Deal(record, isLocal).NoAwait();
            _audioPlayer.PlayRandomFromGroup(GamePlayAudio.GameCardSpawn);
            await UniTask.Delay(TimeSpan.FromSeconds(0.3f), cancellationToken: _lifetime.Token);
        }

        private async UniTask Deal(PlayerSnapshotRecord.CardAdd record, bool isLocal)
        {
            var isActionDraw = _draws.Take(record, out var fromGrave);
            Vector2? spawnPosition = fromGrave
                ? GravediggerPosition.Resolve(_gameContext, record.PlayerId)
                : null;
            var card = await _cardFactory.Create(_lifetime, isLocal, record.CardId, record.Type, spawnPosition);

            if (isActionDraw == true && card.Lifetime.IsTerminated == false)
                _floatingText.ShowHandChange(card.Transform.Position, isLocal, added: true);
        }
    }
}