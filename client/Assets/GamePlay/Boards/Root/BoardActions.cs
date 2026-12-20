using Cysharp.Threading.Tasks;
using GamePlay.Services;
using Shared;
using UnityEngine;

namespace GamePlay.Boards
{
    public class BoardActions : IBoardActions
    {
        public BoardActions(IGameActionRequests requests)
        {
            _requests = requests;
        }

        private readonly IGameActionRequests _requests;

        public void Flag(Vector2Int position)
        {
            _requests.Request(new SharedGameAction.SetFlag
            {
                Position = position.ToPosition()
            }).Forget();
        }

        public void Unflag(Vector2Int position)
        {
            _requests.Request(new SharedGameAction.RemoveFlag
            {
                Position = position.ToPosition()
            }).Forget();
        }

        public void Open(Vector2Int position)
        {
            _requests.Request(new SharedGameAction.Open
            {
                Position = position.ToPosition()
            }).Forget();
        }

        public void OpenMultiple(Vector2Int position)
        {
            _requests.Request(new SharedGameAction.OpenMultiple
            {
                Position = position.ToPosition()
            }).Forget();
        }
    }
}
