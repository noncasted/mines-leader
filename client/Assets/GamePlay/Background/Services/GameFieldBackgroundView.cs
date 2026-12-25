using Internal;
using UnityEngine;
using UnityEngine.UI;

namespace GamePlay.Background
{
    [DisallowMultipleComponent]
    public class GameFieldBackgroundView : MonoBehaviour, IGameFieldBackgroundView, ISceneService
    {
        [SerializeField] private Image _left;
        [SerializeField] private Image _right;

        public Image Left => _left;
        public Image Right => _right;

        public void Create(IScopeBuilder builder)
        {
            builder.RegisterComponent(this)
                   .As<IGameFieldBackgroundView>();
        }
    }
}
