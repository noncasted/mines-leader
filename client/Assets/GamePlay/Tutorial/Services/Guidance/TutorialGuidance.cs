using System;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Cards;
using GamePlay.Loop;
using GamePlay.Services;
using GamePlay.UI;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Tutorial
{
    public sealed class TutorialGuidance
    {
        public TutorialGuidance(
            PlayersOverlayUIBindings overlay,
            IGameContext context,
            IGameInput input,
            IUpdater updater,
            TutorialRequests requests,
            TutorialOverlay tutorialOverlay)
        {
            _host = overlay.GetComponent<TutorialPanelHost>();
            _mana = overlay.Player.Resources.Container.Mana.RectTransform;
            _turns = overlay.Player.Resources.Container.Turns.RectTransform;
            _health = overlay.Player.Resources.Container.Health.RectTransform;
            _buffs = overlay.Player.Buffs.RectTransform;
            _opponent = overlay.Opponent.RectTransform;
            _context = context;
            _input = input;
            _updater = updater;
            _requests = requests;
            _tutorialOverlay = tutorialOverlay;
        }

        private readonly TutorialPanelHost _host;
        private readonly RectTransform _mana;
        private readonly RectTransform _turns;
        private readonly RectTransform _health;
        private readonly RectTransform _buffs;
        private readonly RectTransform _opponent;
        private readonly IGameContext _context;
        private readonly IGameInput _input;
        private readonly IUpdater _updater;
        private readonly TutorialRequests _requests;
        private readonly TutorialOverlay _tutorialOverlay;

        public async UniTask Show(IReadOnlyLifetime lifetime, TutorialScenario scenario)
        {
            var panel = _host.CreatePanel();
            var completion = new UniTaskCompletionSource();
            panel.Menu.ListenClick(lifetime, () => completion.TrySetResult());

            var focus = scenario.Focus;
            var step = lifetime.Child();
            panel.ShowHint(scenario);
            Present(step, panel, scenario, completion);
            scenario.Updated.Advise(lifetime, () => {
                panel.ShowHint(scenario);

                // A rejected board request can update the hint during the same press as an inspection.
                // Keep the inspection subscription until the focus actually changes.
                if (focus == scenario.Focus)
                    return;

                step.Terminate();
                focus = scenario.Focus;
                step = lifetime.Child();
                Present(step, panel, scenario, completion);
            });

            await completion.Task.AttachExternalCancellation(lifetime.Token);
        }

        private void Present(
            IReadOnlyLifetime step,
            TutorialPanel panel,
            TutorialScenario scenario,
            UniTaskCompletionSource completion)
        {
            var focus = scenario.Focus;
            var pointer = panel.Pointer;
            var ownBoard = _context.Self.Board;
            var opponentBoard = _context.Other.Board;

            panel.SetRightSide(focus is TutorialFocus.OpponentIntro or TutorialFocus.OpponentTurn or TutorialFocus.Trebuchet);

            switch (focus)
            {
                case TutorialFocus.Opening:
                case TutorialFocus.Chord:
                    pointer.Cell(step, _updater, OwnCell(scenario.Target.Value));
                    break;
                case TutorialFocus.Turns:
                case TutorialFocus.Mana:
                case TutorialFocus.Health:
                case TutorialFocus.Buffs:
                case TutorialFocus.YourTurn:
                    var row = focus switch
                    {
                        TutorialFocus.Turns => _turns,
                        TutorialFocus.Mana => _mana,
                        TutorialFocus.Health => _health,
                        TutorialFocus.Buffs => _buffs,
                        TutorialFocus.YourTurn => _turns,
                        _ => throw new ArgumentOutOfRangeException(nameof(focus), focus, null)
                    };
                    pointer.Row(step, _updater, row);
                    InspectAnyTap();
                    break;
                case TutorialFocus.Flag:
                    pointer.Clue(step, OwnCell(scenario.Target.Value));
                    pointer.Cell(step, _updater, OwnCell(TutorialOptions.Mine));
                    break;
                case TutorialFocus.Bloodhound:
                case TutorialFocus.ZipZap:
                    var type = focus == TutorialFocus.Bloodhound ? CardType.Bloodhound : CardType.ZipZap;
                    GuideCard(step, pointer, type, OwnCell(scenario.Target.Value));
                    break;
                case TutorialFocus.CoinToss:
                    GuideCard(step, pointer, CardType.CoinToss, null);
                    break;
                case TutorialFocus.OpponentIntro:
                    _tutorialOverlay.ShowOpponent();
                    pointer.Row(step, _updater, _opponent);
                    InspectAnyTap();
                    break;
                case TutorialFocus.OpponentTurn:
                    break;
                case TutorialFocus.Trebuchet:
                    GuideCard(step, pointer, CardType.Trebuchet, OpponentCell(scenario.Target.Value));
                    break;
                case TutorialFocus.Complete:
                    OnAnyTap(() => completion.TrySetResult());
                    break;
                default:
                    throw new ArgumentOutOfRangeException(nameof(focus), focus, null);
            }

            IBoardCell OwnCell(Position position) => ownBoard.GetSyncedCell(_context.Self.Id, position);
            IBoardCell OpponentCell(Position position) => opponentBoard.GetSyncedCell(_context.Other.Id, position);

            void InspectAnyTap() => OnAnyTap(() => _requests.Inspect(focus));

            void OnAnyTap(Action onTap)
            {
                // Ignore the press that just triggered this step; react on the next tap anywhere.
                var armed = _input.Open.Value == false;
                _input.Open.Advise(step, (_, pressed) => {
                    if (pressed == false)
                    {
                        armed = true;
                        return;
                    }

                    if (armed)
                        onTap();
                });
            }
        }

        private void GuideCard(IReadOnlyLifetime step, TutorialPointer pointer, CardType type, IBoardCell target)
        {
            _context.Self.Hand.Entries.View(step, (entry, card) => {
                // The previous card can still be in hand until its confirmed drop starts.
                if (card.Type != type)
                    return;

                var local = (ILocalCard)card;
                local.IsInSpawnAnimation.View(entry, (ready, spawning) => {
                    if (spawning)
                        return;

                    local.PointerHandler.IsPressed.View(ready, (gesture, pressed) => {
                        if (pressed)
                        {
                            if (target != null)
                                pointer.Cell(gesture, _updater, target);
                        }
                        else
                        {
                            pointer.Card(gesture, _updater, card.Transform);
                        }
                    });
                });
            });
        }
    }
}
