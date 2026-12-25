using System;
using UnityEngine;

namespace Menu.Background
{
    public readonly struct MenuBackgroundTheme
    {
        public required Color BaseInk0 { get; init; }
        public required Color BaseInk1 { get; init; }
        public required Color BaseInk2 { get; init; }
        public required Color ThreadDim { get; init; }
        public required Color ThreadMid { get; init; }
        public required Color ThreadAlt { get; init; }
        public required Color ThreadHigh { get; init; }
        public required Color PipColor { get; init; }
        public required Color NodeColor { get; init; }
        public required Color FoundColor { get; init; }
        public required float WaveSpeed { get; init; }

        // Strictly dark Apollo 46-color palette tokens (non-distracting ambient luminance)
        private static readonly Color Ink0 = Rgb(9, 10, 20);
        private static readonly Color Ink1 = Rgb(16, 20, 31);
        private static readonly Color Ink2 = Rgb(21, 29, 40);
        private static readonly Color Ink3 = Rgb(32, 46, 55);
        private static readonly Color Ink4 = Rgb(57, 74, 80);
        private static readonly Color Ink5 = Rgb(87, 114, 119);
        private static readonly Color Blue0 = Rgb(23, 32, 56);
        private static readonly Color Blue1 = Rgb(37, 58, 94);
        private static readonly Color Blue2 = Rgb(60, 94, 139);
        private static readonly Color Green0 = Rgb(25, 51, 45);
        private static readonly Color Green1 = Rgb(37, 86, 46);
        private static readonly Color Purp0 = Rgb(30, 29, 57);
        private static readonly Color Purp1 = Rgb(64, 39, 81);
        private static readonly Color Red0 = Rgb(36, 21, 39);
        private static readonly Color Red1 = Rgb(65, 29, 49);
        private static readonly Color Wood0 = Rgb(77, 43, 50);
        private static readonly Color Gold0 = Rgb(52, 28, 39);
        private static readonly Color Gold1 = Rgb(96, 44, 44);
        private static readonly Color Gold2 = Rgb(136, 75, 43);
        private static readonly Color Gold3 = Rgb(190, 119, 43);
        private static readonly Color Gold4 = Rgb(222, 158, 65);

        public static readonly MenuBackgroundTheme Play = new()
        {
            BaseInk0 = Ink0,
            BaseInk1 = Ink1,
            BaseInk2 = Blue0,
            ThreadDim = Ink2,
            ThreadMid = Blue1,
            ThreadAlt = Purp1,
            ThreadHigh = Ink4,
            PipColor = Wood0,
            NodeColor = Ink4,
            FoundColor = Gold3,
            WaveSpeed = 1.05f
        };

        public static readonly MenuBackgroundTheme Unlocks = new()
        {
            BaseInk0 = Ink0,
            BaseInk1 = Ink1,
            BaseInk2 = Red0,
            ThreadDim = Gold0,
            ThreadMid = Wood0,
            ThreadAlt = Red1,
            ThreadHigh = Gold1,
            PipColor = Gold2,
            NodeColor = Wood0,
            FoundColor = Gold3,
            WaveSpeed = 0.92f
        };

        public static readonly MenuBackgroundTheme Decks = new()
        {
            BaseInk0 = Ink0,
            BaseInk1 = Ink1,
            BaseInk2 = Purp0,
            ThreadDim = Ink2,
            ThreadMid = Purp1,
            ThreadAlt = Blue1,
            ThreadHigh = Ink4,
            PipColor = Purp1,
            NodeColor = Ink4,
            FoundColor = Gold3,
            WaveSpeed = 1.00f
        };

        public static readonly MenuBackgroundTheme Profile = new()
        {
            BaseInk0 = Ink0,
            BaseInk1 = Ink1,
            BaseInk2 = Green0,
            ThreadDim = Ink2,
            ThreadMid = Green1,
            ThreadAlt = Blue0,
            ThreadHigh = Ink4,
            PipColor = Ink3,
            NodeColor = Ink4,
            FoundColor = Gold3,
            WaveSpeed = 0.95f
        };

        public static readonly MenuBackgroundTheme Settings = new()
        {
            BaseInk0 = Ink0,
            BaseInk1 = Ink1,
            BaseInk2 = Ink2,
            ThreadDim = Ink2,
            ThreadMid = Ink3,
            ThreadAlt = Blue0,
            ThreadHigh = Ink4,
            PipColor = Ink4,
            NodeColor = Ink5,
            FoundColor = Gold3,
            WaveSpeed = 0.85f
        };

        public static readonly MenuBackgroundTheme Searching = new()
        {
            BaseInk0 = Ink0,
            BaseInk1 = Ink1,
            BaseInk2 = Green0,
            ThreadDim = Blue0,
            ThreadMid = Blue1,
            ThreadAlt = Green1,
            ThreadHigh = Blue2,
            PipColor = Gold2,
            NodeColor = Ink5,
            FoundColor = Gold3,
            WaveSpeed = 1.65f
        };

        public static readonly MenuBackgroundTheme MatchFound = new()
        {
            BaseInk0 = Ink0,
            BaseInk1 = Ink1,
            BaseInk2 = Blue0,
            ThreadDim = Green0,
            ThreadMid = Green1,
            ThreadAlt = Gold2,
            ThreadHigh = Gold3,
            PipColor = Gold3,
            NodeColor = Gold4,
            FoundColor = Gold4,
            WaveSpeed = 2.35f
        };

        public static MenuBackgroundTheme ForTab(MenuTab tab)
        {
            return tab switch
            {
                MenuTab.Play => Play,
                MenuTab.Unlocks => Unlocks,
                MenuTab.Decks => Decks,
                MenuTab.Profile => Profile,
                MenuTab.Settings => Settings,
                _ => throw new ArgumentOutOfRangeException(nameof(tab), tab, "Unknown menu tab")
            };
        }

        public static MenuBackgroundTheme Lerp(in MenuBackgroundTheme a, in MenuBackgroundTheme b, float t)
        {
            return new MenuBackgroundTheme
            {
                BaseInk0 = Color.Lerp(a.BaseInk0, b.BaseInk0, t),
                BaseInk1 = Color.Lerp(a.BaseInk1, b.BaseInk1, t),
                BaseInk2 = Color.Lerp(a.BaseInk2, b.BaseInk2, t),
                ThreadDim = Color.Lerp(a.ThreadDim, b.ThreadDim, t),
                ThreadMid = Color.Lerp(a.ThreadMid, b.ThreadMid, t),
                ThreadAlt = Color.Lerp(a.ThreadAlt, b.ThreadAlt, t),
                ThreadHigh = Color.Lerp(a.ThreadHigh, b.ThreadHigh, t),
                PipColor = Color.Lerp(a.PipColor, b.PipColor, t),
                NodeColor = Color.Lerp(a.NodeColor, b.NodeColor, t),
                FoundColor = Color.Lerp(a.FoundColor, b.FoundColor, t),
                WaveSpeed = Mathf.Lerp(a.WaveSpeed, b.WaveSpeed, t)
            };
        }

        private static Color Rgb(byte r, byte g, byte b)
        {
            return new Color32(r, g, b, 255);
        }
    }
}
