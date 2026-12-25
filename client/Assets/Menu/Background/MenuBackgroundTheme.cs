using System;
using UnityEngine;

namespace Menu.Background
{
    public readonly struct MenuBackgroundTheme
    {
        public MenuBackgroundTheme(
            Color baseInk0,
            Color baseInk1,
            Color baseInk2,
            Color threadDim,
            Color threadMid,
            Color threadAlt,
            Color threadHigh,
            Color pipColor,
            Color nodeColor,
            Color foundColor,
            float waveSpeed)
        {
            BaseInk0 = baseInk0;
            BaseInk1 = baseInk1;
            BaseInk2 = baseInk2;
            ThreadDim = threadDim;
            ThreadMid = threadMid;
            ThreadAlt = threadAlt;
            ThreadHigh = threadHigh;
            PipColor = pipColor;
            NodeColor = nodeColor;
            FoundColor = foundColor;
            WaveSpeed = waveSpeed;
        }

        public readonly Color BaseInk0;
        public readonly Color BaseInk1;
        public readonly Color BaseInk2;
        public readonly Color ThreadDim;
        public readonly Color ThreadMid;
        public readonly Color ThreadAlt;
        public readonly Color ThreadHigh;
        public readonly Color PipColor;
        public readonly Color NodeColor;
        public readonly Color FoundColor;
        public readonly float WaveSpeed;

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

        public static readonly MenuBackgroundTheme Play = new(
            Ink0, Ink1, Blue0, Ink2, Blue1, Purp1, Ink4, Wood0, Ink4, Gold3, 1.05f);

        public static readonly MenuBackgroundTheme Unlocks = new(
            Ink0, Ink1, Red0, Gold0, Wood0, Red1, Gold1, Gold2, Wood0, Gold3, 0.92f);

        public static readonly MenuBackgroundTheme Decks = new(
            Ink0, Ink1, Purp0, Ink2, Purp1, Blue1, Ink4, Purp1, Ink4, Gold3, 1.00f);

        public static readonly MenuBackgroundTheme Profile = new(
            Ink0, Ink1, Green0, Ink2, Green1, Blue0, Ink4, Ink3, Ink4, Gold3, 0.95f);

        public static readonly MenuBackgroundTheme Settings = new(
            Ink0, Ink1, Ink2, Ink2, Ink3, Blue0, Ink4, Ink4, Ink5, Gold3, 0.85f);

        public static readonly MenuBackgroundTheme Searching = new(
            Ink0, Ink1, Green0, Blue0, Blue1, Green1, Blue2, Gold2, Ink5, Gold3, 1.65f);

        public static readonly MenuBackgroundTheme MatchFound = new(
            Ink0, Ink1, Blue0, Green0, Green1, Gold2, Gold3, Gold3, Gold4, Gold4, 2.35f);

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
            return new MenuBackgroundTheme(
                Color.Lerp(a.BaseInk0, b.BaseInk0, t),
                Color.Lerp(a.BaseInk1, b.BaseInk1, t),
                Color.Lerp(a.BaseInk2, b.BaseInk2, t),
                Color.Lerp(a.ThreadDim, b.ThreadDim, t),
                Color.Lerp(a.ThreadMid, b.ThreadMid, t),
                Color.Lerp(a.ThreadAlt, b.ThreadAlt, t),
                Color.Lerp(a.ThreadHigh, b.ThreadHigh, t),
                Color.Lerp(a.PipColor, b.PipColor, t),
                Color.Lerp(a.NodeColor, b.NodeColor, t),
                Color.Lerp(a.FoundColor, b.FoundColor, t),
                Mathf.Lerp(a.WaveSpeed, b.WaveSpeed, t));
        }

        private static Color Rgb(byte r, byte g, byte b)
        {
            return new Color32(r, g, b, 255);
        }
    }
}
