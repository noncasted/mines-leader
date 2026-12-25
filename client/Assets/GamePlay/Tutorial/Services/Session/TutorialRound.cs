using System;
using GamePlay.Loop;
using GamePlay.Players;
using Internal;
using Meta;
using Shared;
using UnityEngine;

namespace GamePlay.Tutorial
{
    public sealed class TutorialRound : IGameRound
    {
        public TutorialRound(IGameContext context, ICardConfigs configs, IEventLoop events)
        {
            _context = context;
            _configs = configs;
            _events = events;
        }

        private const int CardCost = 1;
        private const int Round1Moves = 5;
        private const int Round2Moves = 3;
        private const int OpponentMoves = 3;
        private const int OpponentMana = 4;
        private const float DefaultRoundTime = 30f;

        private readonly IGameContext _context;
        private readonly ICardConfigs _configs;
        private readonly IEventLoop _events;
        private readonly ViewableProperty<IGamePlayer> _player = new();
        private readonly ViewableProperty<float> _roundTime = new(DefaultRoundTime);

        private IReadOnlyLifetime _lifetime;
        private ILifetime _turnLifetime;
        private Guid? _activeModifierId;
        private int _currentBaseMoves = Round1Moves;

        public IViewableProperty<IGamePlayer> Player => _player;
        public IViewableProperty<float> RoundTime => _roundTime;
        public bool IsTurnAllowed => !Scenario.Completed && _player.Value == _context.Self;
        public TutorialScenario Scenario { get; private set; }

        public void Start(IReadOnlyLifetime lifetime, IGamePlayer self, IGamePlayer opponent)
        {
            _lifetime = lifetime;
            var size = self.Board.ConstructionDataData.Size;

            if (size != new Vector2Int(TutorialOptions.Width, TutorialOptions.Height))
                throw new InvalidOperationException($"Unexpected tutorial board size {size}");

            var configs = _configs.Value;
            Scenario = new TutorialScenario(self.Id, opponent.Id, configs);
            _context.AddPlayer(self);
            _context.AddPlayer(opponent);
            _context.SetGameStarted(CardCost);

            var mana = configs.BloodHound_Normal.ManaCost + configs.CoinToss_Normal.ManaCost + configs.ZipZap_Normal.ManaCost;
            self.Mana.Set(mana, mana, mana);
            self.Turns.Set(Round1Moves, Round1Moves, Round1Moves, true);
            self.Health.Set(TutorialOptions.Health, TutorialOptions.Health, TutorialOptions.Health);

            opponent.Mana.Set(OpponentMana, OpponentMana, OpponentMana);
            opponent.Turns.Set(OpponentMoves, OpponentMoves, OpponentMoves, false);
            opponent.Health.Set(TutorialOptions.Health, TutorialOptions.Health, TutorialOptions.Health);

            _roundTime.Set(DefaultRoundTime);
            SetActivePlayer(self);
        }

        public void SyncBoards()
        {
            _context.Self.Board.UpdateState(Scenario.Mines, Scenario.Flags);
            _context.Other.Board.UpdateState(Scenario.OpponentMines, Scenario.OpponentFlags);
        }

        public void Spend(INetworkContext action, TutorialChange change)
        {
            var player = _context.Self;
            player.Health.Set(Scenario.Health, TutorialOptions.Health, TutorialOptions.Health);

            if (change.Damaged == false)
            {
                var turns = player.Turns.Current.Value;
                var resultMax = player.Turns.ResultMax.Value;

                if (action is SharedGameAction.CardUse card)
                {
                    var cost = _configs.Value.All[card.Payload.Type].ManaCost;
                    var mana = player.Mana;
                    mana.Set(mana.Current.Value - cost, mana.BaseMax.Value, mana.ResultMax.Value);
                    turns -= CardCost;
                }
                else if (action is SharedGameAction.Open or SharedGameAction.OpenMultiple)
                {
                    turns--;
                }

                if (change.Modifier != null)
                {
                    var overview = change.Modifier;
                    _activeModifierId = overview.SourceId;
                    player.Modifiers.UpdateOverview(overview);

                    if (overview.Type == PlayerModifier.AdditionalMoves)
                    {
                        var bonus = (int)overview.Value;
                        turns += bonus;
                        resultMax += bonus;
                    }
                }

                player.Turns.Set(turns, _currentBaseMoves, resultMax, !Scenario.Completed);
            }

            SyncBoards();
        }

        public void BeginOpponentTurn()
        {
            var self = _context.Self;
            var opponent = _context.Other;

            self.Turns.Set(self.Turns.Current.Value, _currentBaseMoves, self.Turns.ResultMax.Value, false);
            opponent.Turns.Set(OpponentMoves, OpponentMoves, OpponentMoves, true);
            _roundTime.Set(DefaultRoundTime);
            SetActivePlayer(opponent);
        }

        public void SpendOpponentTurn(bool costsMove)
        {
            var opponent = _context.Other;
            if (costsMove)
            {
                var turns = Math.Max(0, opponent.Turns.Current.Value - 1);
                opponent.Turns.Set(turns, OpponentMoves, OpponentMoves, true);
            }

            SyncBoards();
        }

        public void BeginSecondPlayerTurn()
        {
            var self = _context.Self;
            var opponent = _context.Other;

            if (_activeModifierId.HasValue)
            {
                self.Modifiers.RemoveOverview(_activeModifierId.Value);
                _activeModifierId = null;
            }

            _currentBaseMoves = Round2Moves;
            var mana = _configs.Value.Trebuchet_Normal.ManaCost;
            self.Mana.Set(mana, mana, mana);
            self.Turns.Set(Round2Moves, Round2Moves, Round2Moves, true);
            opponent.Turns.Set(opponent.Turns.Current.Value, OpponentMoves, OpponentMoves, false);

            _roundTime.Set(DefaultRoundTime);
            SetActivePlayer(self);
            SyncBoards();
        }

        public void TrySkip()
        {
        }

        private void SetActivePlayer(IGamePlayer active)
        {
            _turnLifetime?.Terminate();
            _turnLifetime = _lifetime.Child();
            _player.Set(active);
            _events.RunCustom<IRoundChanged>(_turnLifetime, (listener, lt) => listener.OnRoundChanged(lt, active));
        }
    }
}
