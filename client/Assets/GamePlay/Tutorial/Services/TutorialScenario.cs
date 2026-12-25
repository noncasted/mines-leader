using System;
using Internal;
using Shared;

namespace GamePlay.Tutorial
{
    public sealed class TutorialScenario
    {
        public TutorialScenario(Guid playerId, CardConfigOptions configs)
        {
            _board = new TutorialBoard(playerId, configs);
            Hint = _step.Hint;
        }

        public const int StepCount = 8;

        private readonly TutorialBoard _board;
        private readonly ViewableDelegate _updated = new();
        private TutorialStep _step = new TutorialOpening();
        private bool _healthExplained;

        public int Mines => _board.Mines;
        public int Flags { get; private set; }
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

        public TutorialChange Apply(INetworkContext action)
        {
            var change = _step.Apply(action, _board);

            if (change.Accepted)
            {
                if (change.Flag != null)
                    Flags++;

                Advance(change.Next, keepStepNumber: false);
                return change;
            }

            if (action is SharedGameAction.Open open &&
                _step is not TutorialOpening and not TutorialInspection and not TutorialComplete &&
                _board.IsMine(open.Position))
            {
                return HitMine(open.Position);
            }

            Retry();
            return change;
        }

        private TutorialChange HitMine(Position position)
        {
            if (_board.IsReservedMine(position))
            {
                if (_healthExplained)
                {
                    Retry();
                    return TutorialChange.Rejected;
                }

                _healthExplained = true;
                if (Health > 1)
                    Health--;

                var next = new TutorialHealth(_step);
                Advance(next, keepStepNumber: true);
                return new TutorialChange(next, damaged: true);
            }

            var updated = _board.Explode(position);
            if (Health > 1)
                Health--;

            if (_healthExplained == false)
            {
                _healthExplained = true;
                var next = new TutorialHealth(_step);
                Advance(next, keepStepNumber: true);
                return new TutorialChange(next, opened: updated, explosion: position, damaged: true);
            }

            Retry();
            return new TutorialChange(_step, opened: updated, explosion: position, damaged: true);
        }

        private void Advance(TutorialStep next, bool keepStepNumber)
        {
            _step = next;
            if (keepStepNumber == false && Completed == false)
                StepNumber++;

            Hint = _step.Hint;
            _updated.Invoke();
        }

        private void Retry()
        {
            Hint = _step.Retry;
            _updated.Invoke();
        }
    }
}
