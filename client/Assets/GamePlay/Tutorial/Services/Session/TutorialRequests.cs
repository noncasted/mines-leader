using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Cards;
using GamePlay.Loop;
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
            IGameContext context,
            ICellsSelection selection,
            BoardSnapshotHandler board,
            CardFactory cards,
            IAudioPlayer audio,
            CardActionSnapshotHandler use)
        {
            _lifetime = lifetime;
            _round = round;
            _context = context;
            _selection = selection;
            _board = board;
            _cards = cards;
            _audio = audio;
            _use = use;
        }

        private readonly IReadOnlyLifetime _lifetime;
        private readonly TutorialRound _round;
        private readonly IGameContext _context;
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
                var change = _round.Scenario.Apply(action, notify: false);
                if (change.Accepted == false)
                {
                    _round.Scenario.NotifyUpdated();
                    return EmptyResponse.Fail(_round.Scenario.Hint);
                }

                _round.Spend(action, change);

                // The scenario owns progression. Serialize the same view mutations as SnapshotReceiver:
                // the next step is presented only after the card or board animation finishes.
                if (change.Use != null)
                    await _use.Handle(change.Use);
                else if (change.Explosion != null || change.Flag != null || change.Opened.Count > 0)
                    await ApplyBoard(change);
                else if (change.Damaged)
                    _audio.PlayRandomFromGroup(GamePlayAudio.GameMineNormal);

                _lifetime.Token.ThrowIfCancellationRequested();
                _round.Scenario.NotifyUpdated();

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
            if (_applying)
                return false;

            var change = _round.Scenario.Inspect(focus);
            if (change.Accepted == false)
                return false;

            if (change.Grant != null)
                Grant(change.Grant);

            if (_round.Scenario.Focus == TutorialFocus.OpponentTurn)
                PlayOpponentTurn(_lifetime).Forget();

            return true;
        }

        private async UniTaskVoid PlayOpponentTurn(IReadOnlyLifetime lifetime)
        {
            _applying = true;

            try
            {
                var opponent = _context.Other;
                _round.BeginOpponentTurn();

                await UniTask.Delay(TimeSpan.FromSeconds(0.55), cancellationToken: lifetime.Token);
                var opened = _round.Scenario.PlayOpponentOpen(TutorialOptions.OpponentOpening);
                await ApplyOpponentBoard(opponent.Id, generated: true, opened: opened);
                _round.SpendOpponentTurn(costsMove: true);

                await UniTask.Delay(TimeSpan.FromSeconds(0.65), cancellationToken: lifetime.Token);
                var flag = _round.Scenario.PlayOpponentFlag(TutorialOptions.OpponentFlag);
                await ApplyOpponentBoard(opponent.Id, generated: false, flag: flag);
                _round.SpendOpponentTurn(costsMove: false);

                await UniTask.Delay(TimeSpan.FromSeconds(0.55), cancellationToken: lifetime.Token);
                var second = _round.Scenario.PlayOpponentOpen(TutorialOptions.OpponentSecondMove);
                await ApplyOpponentBoard(opponent.Id, generated: false, opened: second);
                _round.SpendOpponentTurn(costsMove: true);

                await UniTask.Delay(TimeSpan.FromSeconds(0.65), cancellationToken: lifetime.Token);
                _round.BeginSecondPlayerTurn();
                _round.Scenario.CompleteOpponentTurn();
            }
            finally
            {
                _applying = false;
            }
        }

        private void Grant(PlayerSnapshotRecord.CardAdd grant)
        {
            _cards.Create(_lifetime, true, grant.CardId, grant.Type).Forget();
            _audio.PlayRandomFromGroup(GamePlayAudio.GameCardSpawn);
        }

        private UniTask ApplyBoard(TutorialChange change)
        {
            var player = _context.Self;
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

        private UniTask ApplyOpponentBoard(
            Guid opponentId,
            bool generated,
            IReadOnlyList<OpenedCell> opened = null,
            BoardSnapshotRecord.Flag flag = null)
        {
            var records = new List<IBoardSnapshotRecord>();
            if (generated)
                records.Add(new BoardSnapshotRecord.Generated());

            if (flag != null)
                records.Add(flag);

            if (opened != null)
            {
                foreach (var cell in opened)
                {
                    records.Add(new BoardSnapshotRecord.CellFree { Position = cell.Position });
                    records.Add(new BoardSnapshotRecord.MinesAround { Position = cell.Position, Count = cell.MinesAround });
                }
            }

            return _board.Handle(new SharedBoardSnapshot { BoardOwnerId = opponentId, Records = records });
        }
    }
}
