using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace GamePlay.Tutorial
{
    [DisallowMultipleComponent]
    public sealed class TutorialPanel : MonoBehaviour
    {
        [SerializeField] private TMP_Text _heading;
        [SerializeField] private TMP_Text _hint;
        [SerializeField] private TMP_Text _instruction;
        [SerializeField] private TMP_Text _progress;
        [SerializeField] private Button _menu;
        [SerializeField] private TMP_Text _menuLabel;
        [SerializeField] private TutorialPointer _pointer;

        private RectTransform _plate;
        private float _defaultPlateX;

        public Button Menu => _menu;
        public TutorialPointer Pointer => _pointer;

        public void ShowHint(TutorialScenario scenario)
        {
            _heading.text = scenario.Title;
            _hint.text = scenario.Hint;
            _instruction.text = scenario.Instruction;
            _progress.text = $"{scenario.StepNumber} / {TutorialScenario.StepCount}";
            _menu.gameObject.SetActive(scenario.Completed == false);
            _menuLabel.text = "Exit tutorial";
        }

        public void SetRightSide(bool onRight)
        {
            if (_plate == null)
            {
                _plate = (RectTransform)_hint.transform.parent;
                _defaultPlateX = _plate.anchoredPosition.x;
            }

            var position = _plate.anchoredPosition;
            position.x = onRight ? -_defaultPlateX : _defaultPlateX;
            _plate.anchoredPosition = position;
        }
    }
}
