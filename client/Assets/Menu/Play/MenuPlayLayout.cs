using System.Collections.Generic;
using Meta;
using UnityEngine;

namespace Menu.Play
{
    public static class MenuPlayLayout
    {
        public static void Arrange(IReadOnlyList<MenuPlayGameMode> modes)
        {
            var count = modes.Count;
            var width = count > 3 ? 256f : 277.5f;
            var spacing = count > 3 ? 24f : 40f;
            var total = count * width + Mathf.Max(count - 1, 0) * spacing;
            var startX = -total * 0.5f + width * 0.5f;

            for (var i = 0; i < count; i++)
            {
                var rect = (RectTransform)modes[i].transform;
                rect.anchorMin = new Vector2(0.5f, 0.5f);
                rect.anchorMax = new Vector2(0.5f, 0.5f);
                rect.pivot = new Vector2(0.5f, 0.5f);
                rect.sizeDelta = new Vector2(width, 457.5f);
                rect.anchoredPosition = new Vector2(startX + i * (width + spacing), 40f);
            }
        }

        public static string FormatCampaignDescription(ICampaign campaign)
        {
            var total = campaign.Stages.Count > 0 ? campaign.Stages.Count : 15;
            var cleared = campaign.CompletedCount.Value;

            if (cleared >= total)
                return $"{cleared}/{total} freed\nAll rivals freed!\nReplay any duel";

            var nextStage = campaign.GetStage(campaign.HighestUnlockedStageId.Value);
            var nextLine = nextStage != null ? $"Next: {nextStage.OpponentName}" : "15 tavern rivals";
            return $"{cleared}/{total} freed\n{nextLine}\nStory & card rewards";
        }
    }
}
