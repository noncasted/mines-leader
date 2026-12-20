using Shared;

namespace Menu.Common
{
    public abstract class GameLoadData
    {
        private GameLoadData()
        {
        }

        public sealed class Tutorial : GameLoadData
        {
        }

        public sealed class Match : GameLoadData
        {
            public Match(SharedMatchmaking.MatchResult result)
            {
                Result = result;
            }

            public SharedMatchmaking.MatchResult Result { get; }
        }
    }
}
