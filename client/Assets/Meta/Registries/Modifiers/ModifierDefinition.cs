using UnityEngine;

namespace Meta
{
    public interface IModifierDefinition
    {
        string Type { get; }
        string Name { get; }
        string Description { get; }
        Sprite Image { get; }

        /// <summary>
        /// Description with the effect size substituted: the direction ("+" or "-") is baked
        /// into the text, so the absolute value of the modifier is passed in.
        /// </summary>
        string Describe(float value);
    }

    public class ModifierDefinition : IModifierDefinition
    {
        public required string Type { get; init; }
        public required string Name { get; init; }
        public required string Description { get; init; }
        public required Sprite Image { get; init; }

        public string Describe(float value)
        {
            var amount = Mathf.RoundToInt(Mathf.Abs(value));

            return string.Format(Description, amount);
        }
    }
}