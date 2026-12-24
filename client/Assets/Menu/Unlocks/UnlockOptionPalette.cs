using System;
using Internal;
using Shared;
using UnityEngine;

namespace Menu.Unlocks;

public readonly struct UnlockOptionPalette
{
    public UnlockOptionPalette(
        string label,
        Color primary,
        Color highlight,
        Color deep,
        Color shaft)
    {
        Label = label;
        Primary = primary;
        Highlight = highlight;
        Deep = deep;
        Shaft = shaft;
    }

    public string Label { get; }
    public Color Primary { get; }
    public Color Highlight { get; }
    public Color Deep { get; }
    public Color Shaft { get; }

    public static UnlockOptionPalette For(CardGroup group)
    {
        return group switch
        {
            CardGroup.Scout => new UnlockOptionPalette(
                "SCOUT",
                Colors.Deck.Scout,
                FromHex(0xE8, 0xC1, 0x70),
                FromHex(0x34, 0x1C, 0x27),
                FromHex(0x88, 0x4B, 0x2B)),
            CardGroup.Attack => new UnlockOptionPalette(
                "ATTACK",
                Colors.Deck.Attack,
                FromHex(0xDA, 0x86, 0x3E),
                FromHex(0x41, 0x1D, 0x31),
                FromHex(0xA5, 0x30, 0x30)),
            CardGroup.Defense => new UnlockOptionPalette(
                "DEFENSE",
                Colors.Deck.Defense,
                FromHex(0x73, 0xBE, 0xD3),
                FromHex(0x17, 0x20, 0x38),
                FromHex(0x3C, 0x5E, 0x8B)),
            CardGroup.Buff => new UnlockOptionPalette(
                "BUFF",
                Colors.Deck.Buff,
                FromHex(0xD0, 0xDA, 0x91),
                FromHex(0x19, 0x33, 0x2D),
                FromHex(0x46, 0x82, 0x32)),
            CardGroup.Debuff => new UnlockOptionPalette(
                "DEBUFF",
                Colors.Deck.Debuff,
                FromHex(0xDF, 0x84, 0xA5),
                FromHex(0x1E, 0x1D, 0x39),
                FromHex(0x7A, 0x36, 0x7B)),
            _ => throw new ArgumentOutOfRangeException(nameof(group), group, null)
        };
    }

    private static Color FromHex(byte red, byte green, byte blue)
    {
        return new Color(red / 255f, green / 255f, blue / 255f, 1f);
    }
}
