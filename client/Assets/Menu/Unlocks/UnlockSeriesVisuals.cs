using System.Globalization;
using Shared;
using UnityEngine;

namespace Menu.Unlocks;

public readonly struct UnlockSeriesVisuals
{
    public const int GlyphCrown = 0;
    public const int GlyphFlag = 1;
    public const int GlyphMine = 2;
    public const int GlyphShovel = 3;
    public const int GlyphCard = 4;
    public const int GlyphShield = 5;
    public const int GlyphMana = 6;

    public required int GlyphIndex { get; init; }
    public required Color Accent { get; init; }
    public required Color Glow { get; init; }

    public static UnlockSeriesVisuals For(InGameAchievementType type)
    {
        return type switch
        {
            InGameAchievementType.MatchesWon => new UnlockSeriesVisuals { GlyphIndex = GlyphCrown, Accent = Hex(0xDE, 0x9E, 0x41), Glow = Hex(0x34, 0x1C, 0x27) },
            InGameAchievementType.MatchesPlayed => new UnlockSeriesVisuals { GlyphIndex = GlyphCrown, Accent = Hex(0xE8, 0xC1, 0x70), Glow = Hex(0x34, 0x1C, 0x27) },
            InGameAchievementType.FlagsSet => new UnlockSeriesVisuals { GlyphIndex = GlyphFlag, Accent = Hex(0x4F, 0x8F, 0xBA), Glow = Hex(0x17, 0x20, 0x38) },
            InGameAchievementType.MinesDetonated => new UnlockSeriesVisuals { GlyphIndex = GlyphMine, Accent = Hex(0xA5, 0x30, 0x30), Glow = Hex(0x41, 0x1D, 0x31) },
            InGameAchievementType.EnemyCellsPlanted => new UnlockSeriesVisuals { GlyphIndex = GlyphMine, Accent = Hex(0xCF, 0x57, 0x3C), Glow = Hex(0x41, 0x1D, 0x31) },
            InGameAchievementType.AttackCardsPlayed => new UnlockSeriesVisuals { GlyphIndex = GlyphMine, Accent = Hex(0xCF, 0x57, 0x3C), Glow = Hex(0x41, 0x1D, 0x31) },
            InGameAchievementType.CellsOpened => new UnlockSeriesVisuals { GlyphIndex = GlyphShovel, Accent = Hex(0x75, 0xA7, 0x43), Glow = Hex(0x19, 0x33, 0x2D) },
            InGameAchievementType.ScoutCardsPlayed => new UnlockSeriesVisuals { GlyphIndex = GlyphCrown, Accent = Hex(0xA8, 0xCA, 0x58), Glow = Hex(0x19, 0x33, 0x2D) },
            InGameAchievementType.CardsPlayed => new UnlockSeriesVisuals { GlyphIndex = GlyphCard, Accent = Hex(0xC6, 0x51, 0x97), Glow = Hex(0x1E, 0x1D, 0x39) },
            InGameAchievementType.DebuffCardsPlayed => new UnlockSeriesVisuals { GlyphIndex = GlyphCard, Accent = Hex(0xA2, 0x3E, 0x8C), Glow = Hex(0x1E, 0x1D, 0x39) },
            InGameAchievementType.DefenseCardsPlayed => new UnlockSeriesVisuals { GlyphIndex = GlyphShield, Accent = Hex(0x73, 0xBE, 0xD3), Glow = Hex(0x17, 0x20, 0x38) },
            InGameAchievementType.BuffsReceived => new UnlockSeriesVisuals { GlyphIndex = GlyphShield, Accent = Hex(0xA8, 0xCA, 0x58), Glow = Hex(0x19, 0x33, 0x2D) },
            InGameAchievementType.BuffCardsPlayed => new UnlockSeriesVisuals { GlyphIndex = GlyphShield, Accent = Hex(0x75, 0xA7, 0x43), Glow = Hex(0x19, 0x33, 0x2D) },
            InGameAchievementType.ManaSpent => new UnlockSeriesVisuals { GlyphIndex = GlyphMana, Accent = Hex(0x73, 0xBE, 0xD3), Glow = Hex(0x17, 0x20, 0x38) },
            _ => new UnlockSeriesVisuals { GlyphIndex = GlyphCrown, Accent = Hex(0xDE, 0x9E, 0x41), Glow = Hex(0x1E, 0x1D, 0x39) }
        };
    }

    public static string ToRoman(int tier)
    {
        return tier switch
        {
            1 => "I",
            2 => "II",
            3 => "III",
            4 => "IV",
            5 => "V",
            _ => tier.ToString(CultureInfo.InvariantCulture)
        };
    }

    public static string FormatCount(long value)
    {
        if (value >= 1_000_000)
            return $"{value / 1_000_000d:0.#}M";

        if (value >= 100_000)
            return $"{value / 1_000}K";

        if (value >= 1_000)
            return $"{value / 1_000d:0.#}K";

        return value.ToString(CultureInfo.InvariantCulture);
    }

    private static Color Hex(byte red, byte green, byte blue)
    {
        return new Color(red / 255f, green / 255f, blue / 255f, 1f);
    }
}
