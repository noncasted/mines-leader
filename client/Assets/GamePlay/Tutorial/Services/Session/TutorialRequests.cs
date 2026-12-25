using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Cards;
using GamePlay.Services;
using Global.Audio;
using Internal;
using Shared;

namespace GamePlay.Tutorial
{
    public sealed class TutorialRequests : IGameActionRequests
    {
        public TutorialRequests(
            IReadOnlyLifetime lifetime,
            TutorialRound round,
            ICellsSelection selection,
            BoardSnapshotHandler board,
            CardFactory cards,
            IAudioPlayer audio,
            CardActionSnapshotHandler use)
        {
            _lifetime = lifetime;
            _round = round;
            _selection = selection;
            _board = board;
            _cards = cards;
            _audio = audio;
            _use = use;
        }

        private readonly IReadOnlyLifetime _lifetime;
        private readonly TutorialRound _round;
        private readonly ICellsSelection _selection;
        private readonly BoardSnapshotHandler _board;
        private readonly CardFactory _cards;
        private readonly IAudioPlayer _audio;
        private readonly CardActionSnapshotHandler _use;
        private bool _applying;

        public async UniTask<EmptyResponse> Request(INetworkContext action)
        {
            if (_applying)
                return EmptyResponse.Failed;

            // A cancelled drag can still carry the previous frame's aim when CardsPointer releases it.
            if (action is SharedGameAction.CardUse { Payload: IBoardCardUsePayload payload } &&
                _selection.Selected.Value?.BoardPosition != payload.Position.ToVector())
                return EmptyResponse.Failed;

            _applying = true;

            try
            {
                var change = _round.Scenario.Apply(action);
                if (change.Accepted == false)
                    return EmptyResponse.Fail(_round.Scenario.Hint);

                _round.Spend(action, change);

                // The scenario owns progression. Serialize the same view mutations as SnapshotReceiver:
                // the next action must see the cells opened by the previous one.
                if (change.Use != null)
                    await _use.Handle(change.Use);
                else if (change.Explosion != null || change.Flag != null || change.Opened.Count > 0)
                    await ApplyBoard(change);
                else if (change.Damaged)
                    _audio.PlayRandomFromGroup(GamePlayAudio.GameMineNormal);

                _lifetime.Token.ThrowIfCancellationRequested();

                if (change.Grant != null)
                    Grant(change.Grant);

                return EmptyResponse.Ok;
            }
            finally
            {
                _applying = false;
            }
        }

        public bool Inspect(TutorialFocus focus)
        {
            var change = _round.Scenario.Inspect(focus);
            if (change.Accepted == false)
                return false;

            if (change.Grant != null)
                Grant(change.Grant);

            return true;
        }

        private void Grant(PlayerSnapshotRecord.CardAdd grant)
        {
            _cards.Create(_lifetime, true, grant.CardId, grant.Type).Forget();
            _audio.PlayRandomFromGroup(GamePlayAudio.GameCardSpawn);
        }

        private UniTask ApplyBoard(TutorialChange change)
        {
            var player = _round.Player.Value;
            var records = new List<IBoardSnapshotRecord>();
            if (player.Board.IsGenerated.Value == false)
                records.Add(new BoardSnapshotRecord.Generated());

            if (change.Flag != null)
                records.Add(change.Flag);

            if (change.Explosion != null)
            {
                records.Add(new BoardSnapshotRecord.Explosion { Position = change.Explosion.Value });
                foreach (var cell in change.Opened)
                    records.Add(new BoardSnapshotRecord.MinesAround { Position = cell.Position, Count = cell.MinesAround });
            }
            else
            {
                foreach (var cell in change.Opened)
                {
                    records.Add(new BoardSnapshotRecord.CellFree { Position = cell.Position });
                    records.Add(new BoardSnapshotRecord.MinesAround { Position = cell.Position, Count = cell.MinesAround });
                }
            }

            return _board.Handle(new SharedBoardSnapshot { BoardOwnerId = player.Id, Records = records });
        }
    }
}
