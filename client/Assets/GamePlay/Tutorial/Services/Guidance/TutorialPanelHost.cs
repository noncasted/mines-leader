using UnityEngine;

namespace GamePlay.Tutorial
{
    [DisallowMultipleComponent]
    public sealed class TutorialPanelHost : MonoBehaviour
    {
        [SerializeField] private TutorialPanel _prefab;

        public TutorialPanel CreatePanel()
        {
            return Instantiate(_prefab, transform);
        }
    }
}
