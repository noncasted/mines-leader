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

        public const int StepCount = 10;

        private readonly TutorialBoard _board;
        private readonly ViewableDelegate _updated = new();
        private TutorialStep _step = new TutorialBoardTour();

        public int Mines => _board.Mines;
        public int Flags { get; private set; }
        public int StepNumber { get; private set; } = 1;
        public TutorialFocus Focus => _step.Focus;
        public string Title => _step.Title;
        public string Hint { get; private set; }
        public string Instruction => _step.Instruction;
        public Position? Target => _step.Target;
        public bool Completed => _step is TutorialComplete;
        public IViewableDelegate Updated => _updated;

        public bool Inspect(TutorialFocus focus)
        {
            if (_step is TutorialInspection inspection && inspection.Focus == focus)
            {
                Advance(inspection.Next());
                return true;
            }

            Retry();
            return false;
        }

        public TutorialChange Apply(INetworkContext action)
        {
            var change = _step.Apply(action, _board);

            if (change.Accepted)
            {
                if (change.Flag != null)
                    Flags++;

                Advance(change.Next);
            }
            else
                Retry();

            return change;
        }

        private void Advance(TutorialStep next)
        {
            _step = next;
            if (Completed == false)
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
