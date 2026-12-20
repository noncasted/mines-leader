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

        public Button Menu => _menu;
        public TutorialPointer Pointer => _pointer;

        public void ShowHint(TutorialScenario scenario)
        {
            _heading.text = scenario.Title;
            _hint.text = scenario.Hint;
            _instruction.text = scenario.Instruction;
            _progress.text = $"{scenario.StepNumber} / {TutorialScenario.StepCount}";
            _menuLabel.text = scenario.Completed ? "Menu" : "Exit tutorial";
        }
    }
}
