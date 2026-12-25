using System;
using Internal;
using Shared;
using UnityEngine;

namespace Menu.Unlocks;

public readonly struct UnlockOptionPalette
{
    public required string Label { get; init; }
    public required Color Primary { get; init; }
    public required Color Highlight { get; init; }
    public required Color Deep { get; init; }
    public required Color Shaft { get; init; }

    public static UnlockOptionPalette For(CardGroup group)
    {
        return group switch
        {
            CardGroup.Scout => new UnlockOptionPalette
            {
                Label = "SCOUT",
                Primary = Colors.Deck.Scout,
                Highlight = FromHex(0xE8, 0xC1, 0x70),
                Deep = FromHex(0x34, 0x1C, 0x27),
                Shaft = FromHex(0x88, 0x4B, 0x2B)
            },
            CardGroup.Attack => new UnlockOptionPalette
            {
                Label = "ATTACK",
                Primary = Colors.Deck.Attack,
                Highlight = FromHex(0xDA, 0x86, 0x3E),
                Deep = FromHex(0x41, 0x1D, 0x31),
                Shaft = FromHex(0xA5, 0x30, 0x30)
            },
            CardGroup.Defense => new UnlockOptionPalette
            {
                Label = "DEFENSE",
                Primary = Colors.Deck.Defense,
                Highlight = FromHex(0x73, 0xBE, 0xD3),
                Deep = FromHex(0x17, 0x20, 0x38),
                Shaft = FromHex(0x3C, 0x5E, 0x8B)
            },
            CardGroup.Buff => new UnlockOptionPalette
            {
                Label = "BUFF",
                Primary = Colors.Deck.Buff,
                Highlight = FromHex(0xD0, 0xDA, 0x91),
                Deep = FromHex(0x19, 0x33, 0x2D),
                Shaft = FromHex(0x46, 0x82, 0x32)
            },
            CardGroup.Debuff => new UnlockOptionPalette
            {
                Label = "DEBUFF",
                Primary = Colors.Deck.Debuff,
                Highlight = FromHex(0xDF, 0x84, 0xA5),
                Deep = FromHex(0x1E, 0x1D, 0x39),
                Shaft = FromHex(0x7A, 0x36, 0x7B)
            },
            _ => throw new ArgumentOutOfRangeException(nameof(group), group, null)
        };
    }

    private static Color FromHex(byte red, byte green, byte blue)
    {
        return new Color(red / 255f, green / 255f, blue / 255f, 1f);
    }
}
