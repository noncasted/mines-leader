using System;
using System.Collections.Generic;
using Internal;
using Shared;

namespace GamePlay.Tutorial
{
    public sealed class TutorialScenario
    {
        public TutorialScenario(Guid playerId, Guid opponentId, CardConfigOptions configs)
        {
            _board = new TutorialBoard(playerId, configs);
            _opponent = new TutorialBoard(opponentId, configs);
            Hint = _step.Hint;
        }

        public const int StepCount = 13;

        private readonly TutorialBoard _board;
        private readonly TutorialBoard _opponent;
        private readonly ViewableDelegate _updated = new();
        private TutorialStep _step = new TutorialOpening();
        private bool _healthExplained;

        public int Mines => _board.Mines;
        public int Flags { get; private set; }
        public int OpponentMines => _opponent.Mines;
        public int OpponentFlags { get; private set; }
        public int Health { get; private set; } = TutorialOptions.Health;
        public int StepNumber { get; private set; } = 1;
        public TutorialFocus Focus => _step.Focus;
        public string Title => _step.Title;
        public string Hint { get; private set; }
        public string Instruction => _step.Instruction;
        public Position? Target => _step.Target;
        public bool Completed => _step is TutorialComplete;
        public IViewableDelegate Updated => _updated;

        public TutorialChange Inspect(TutorialFocus focus)
        {
            if (_step is TutorialInspection inspection && inspection.Focus == focus)
            {
                var grant = inspection.Grant(_board.PlayerId);
                var next = inspection.Next();
                Advance(next, keepStepNumber: inspection.IsDetour);
                return new TutorialChange(next, grant: grant);
            }

            Retry();
            return TutorialChange.Rejected;
        }

        public TutorialChange Apply(INetworkContext action, bool notify = true)
        {
            var change = _step.Apply(action, _board, _opponent);

            if (change.Accepted)
            {
                if (change.Flag != null)
                    Flags++;

                Advance(change.Next, keepStepNumber: false, notify: notify);
                return change;
            }

            if (action is SharedGameAction.Open open &&
                _step is not TutorialOpening and not TutorialInspection and not TutorialOpponentTurn and not TutorialComplete &&
                _board.IsMine(open.Position))
            {
                return HitMine(open.Position, notify);
            }

            Retry(notify);
            return change;
        }

        public void NotifyUpdated()
        {
            _updated.Invoke();
        }

        public IReadOnlyList<OpenedCell> PlayOpponentOpen(Position position)
        {
            if (_step is not TutorialOpponentTurn)
                throw new InvalidOperationException($"Cannot play opponent move during {_step.Focus}");

            return _opponent.Reveal(new[] { position });
        }

        public BoardSnapshotRecord.Flag PlayOpponentFlag(Position position)
        {
            if (_step is not TutorialOpponentTurn)
                throw new InvalidOperationException($"Cannot play opponent flag during {_step.Focus}");

            OpponentFlags++;
            return new BoardSnapshotRecord.Flag { Position = position, IsFlagged = true };
        }

        public void CompleteOpponentTurn()
        {
            if (_step is not TutorialOpponentTurn)
                throw new InvalidOperationException($"Cannot complete opponent turn during {_step.Focus}");

            Advance(new TutorialYourTurn(), keepStepNumber: false);
        }

        private TutorialChange HitMine(Position position, bool notify)
        {
            if (_board.IsReservedMine(position))
            {
                if (_healthExplained)
                {
                    Retry(notify);
                    return TutorialChange.Rejected;
                }

                _healthExplained = true;
                if (Health > 1)
                    Health--;

                var next = new TutorialHealth(_step);
                Advance(next, keepStepNumber: true, notify: notify);
                return new TutorialChange(next, damaged: true);
            }

            var updated = _board.Explode(position);
            if (Health > 1)
                Health--;

            if (_healthExplained == false)
            {
                _healthExplained = true;
                var next = new TutorialHealth(_step);
                Advance(next, keepStepNumber: true, notify: notify);
                return new TutorialChange(next, opened: updated, explosion: position, damaged: true);
            }

            Retry(notify);
            return new TutorialChange(_step, opened: updated, explosion: position, damaged: true);
        }

        private void Advance(TutorialStep next, bool keepStepNumber, bool notify = true)
        {
            _step = next;
            if (keepStepNumber == false && Completed == false)
                StepNumber++;

            Hint = _step.Hint;
            if (notify)
                _updated.Invoke();
        }

        private void Retry(bool notify = true)
        {
            Hint = _step.Retry;
            if (notify)
                _updated.Invoke();
        }
    }
}
