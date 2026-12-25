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
            TutorialRequests requests)
        {
            _host = overlay.GetComponent<TutorialPanelHost>();
            _mana = overlay.Player.Resources.Container.Mana.RectTransform;
            _turns = overlay.Player.Resources.Container.Turns.RectTransform;
            _health = overlay.Player.Resources.Container.Health.RectTransform;
            _context = context;
            _input = input;
            _updater = updater;
            _requests = requests;
        }

        private readonly TutorialPanelHost _host;
        private readonly RectTransform _mana;
        private readonly RectTransform _turns;
        private readonly RectTransform _health;
        private readonly IGameContext _context;
        private readonly IGameInput _input;
        private readonly IUpdater _updater;
        private readonly TutorialRequests _requests;

        public async UniTask Show(IReadOnlyLifetime lifetime, TutorialScenario scenario)
        {
            var panel = _host.CreatePanel();
            var completion = new UniTaskCompletionSource();
            panel.Menu.ListenClick(lifetime, () => completion.TrySetResult());

            var focus = scenario.Focus;
            var step = lifetime.Child();
            panel.ShowHint(scenario);
            Present(step, panel, scenario);
            scenario.Updated.Advise(lifetime, () => {
                panel.ShowHint(scenario);

                // A rejected board request can update the hint during the same press as an inspection.
                // Keep the inspection subscription until the focus actually changes.
                if (focus == scenario.Focus)
                    return;

                step.Terminate();
                focus = scenario.Focus;
                step = lifetime.Child();
                Present(step, panel, scenario);
            });

            await completion.Task.AttachExternalCancellation(lifetime.Token);
        }

        private void Present(IReadOnlyLifetime step, TutorialPanel panel, TutorialScenario scenario)
        {
            var focus = scenario.Focus;
            var pointer = panel.Pointer;
            var board = _context.Self.Board;

            switch (focus)
            {
                case TutorialFocus.Opening:
                    pointer.Cell(step, _updater, Cell(scenario.Target.Value));
                    break;
                case TutorialFocus.Turns:
                case TutorialFocus.Mana:
                case TutorialFocus.Health:
                    var row = focus switch
                    {
                        TutorialFocus.Turns => _turns,
                        TutorialFocus.Mana => _mana,
                        TutorialFocus.Health => _health,
                        _ => throw new ArgumentOutOfRangeException(nameof(focus), focus, null)
                    };
                    pointer.Row(step, _updater, row);
                    InspectAnyTap();
                    break;
                case TutorialFocus.Flag:
                case TutorialFocus.Neighbour:
                    pointer.Clue(step, Cell(scenario.Target.Value));
                    var target = focus == TutorialFocus.Flag ? TutorialOptions.Mine : TutorialOptions.SafeNeighbour;
                    pointer.Cell(step, _updater, Cell(target));
                    break;
                case TutorialFocus.Bloodhound:
                case TutorialFocus.ZipZap:
                    var type = focus == TutorialFocus.Bloodhound ? CardType.Bloodhound : CardType.ZipZap;
                    GuideCard(step, pointer, type, Cell(scenario.Target.Value));
                    break;
                case TutorialFocus.FreePlay:
                    break;
                case TutorialFocus.Complete:
                    pointer.Menu(step, _updater, (RectTransform)panel.Menu.transform);
                    break;
                default:
                    throw new ArgumentOutOfRangeException(nameof(focus), focus, null);
            }

            IBoardCell Cell(Position position) => board.GetSyncedCell(_context.Self.Id, position);

            void InspectAnyTap()
            {
                // Ignore the press that just triggered this step; dismiss on the next tap anywhere.
                var armed = _input.Open.Value == false;
                _input.Open.Advise(step, (_, pressed) => {
                    if (pressed == false)
                    {
                        armed = true;
                        return;
                    }

                    if (armed)
                        _requests.Inspect(focus);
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
                            pointer.Cell(gesture, _updater, target);
                        else
                            pointer.Card(gesture, _updater, card.Transform);
                    });
                });
            });
        }
    }
}
