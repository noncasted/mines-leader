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
        public TutorialRound(IGameContext context, ICardConfigs configs)
        {
            _context = context;
            _configs = configs;
        }

        // Three openings and two cards. Placing a flag does not cost a move.
        private const int CardCost = 1;
        private const int Moves = 3 + 2 * CardCost;

        private readonly IGameContext _context;
        private readonly ICardConfigs _configs;
        private readonly ViewableProperty<IGamePlayer> _player = new();

        public IViewableProperty<IGamePlayer> Player => _player;
        public IViewableProperty<float> RoundTime { get; } = new ViewableProperty<float>();
        public bool IsTurnAllowed => !Scenario.Completed;
        public TutorialScenario Scenario { get; private set; }

        public void Start(IGamePlayer player)
        {
            var size = player.Board.ConstructionDataData.Size;

            if (size != new Vector2Int(TutorialOptions.Width, TutorialOptions.Height))
                throw new InvalidOperationException($"Unexpected tutorial board size {size}");

            var configs = _configs.Value;
            Scenario = new TutorialScenario(player.Id, configs);
            _context.AddPlayer(player);
            _context.SetGameStarted(CardCost);

            var mana = configs.BloodHound_Normal.ManaCost + configs.ZipZap_Normal.ManaCost;
            player.Mana.Set(mana, mana, mana);
            player.Turns.Set(Moves, Moves, Moves, true);
            player.Health.Set(TutorialOptions.Health, TutorialOptions.Health, TutorialOptions.Health);
            player.Board.UpdateState(Scenario.Mines, Scenario.Flags);
            _player.Set(player);
        }

        public void Spend(INetworkContext action, TutorialChange change)
        {
            var player = _context.Self;
            player.Health.Set(Scenario.Health, TutorialOptions.Health, TutorialOptions.Health);

            if (change.Damaged == false)
            {
                var turns = player.Turns.Current.Value;
                if (action is SharedGameAction.CardUse card)
                {
                    var cost = _configs.Value.All[card.Payload.Type].ManaCost;
                    var mana = player.Mana;
                    mana.Set(mana.Current.Value - cost, mana.BaseMax.Value, mana.ResultMax.Value);
                    turns -= CardCost;
                }
                else if (action is SharedGameAction.Open)
                    turns--;

                player.Turns.Set(turns, Moves, Moves, !Scenario.Completed);
            }

            player.Board.UpdateState(Scenario.Mines, Scenario.Flags);
        }

        public void TrySkip()
        {
            throw new InvalidOperationException("The tutorial has a single turn.");
        }
    }
}
