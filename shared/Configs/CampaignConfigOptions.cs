using System.Collections.Generic;
using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    [SharedGrainState(Table = "configs", State = "campaign_config", Key = GrainKeyType.String,
        Lookup = "CampaignConfig")]
    public partial class CampaignConfigOptions : INetworkContext
    {
        public const int IntroCutsceneId = 1;

        public List<CampaignStageConfig> Stages { get; init; } = new List<CampaignStageConfig>();

        public CampaignStageConfig GetStage(int stageId)
        {
            foreach (var stage in Stages)
            {
                if (stage.Id == stageId)
                    return stage;
            }

            return null;
        }

        public static CampaignConfigOptions CreateDefault()
        {
            return new CampaignConfigOptions
            {
                Stages = new List<CampaignStageConfig>
                {
                    Stage(1, CampaignAct.TavernHall, "bruno", "Bruno the Simple", "Tavern Brawler",
                        "Cannot remember how many nights he sat at this table.",
                        BotProfile.Easy, 3, false, 0,
                        new List<CardType>
                        {
                            CardType.Bloodhound, CardType.Adrenaline, CardType.Focus,
                            CardType.Medic, CardType.ManaSurge, CardType.Shield
                        },
                        new List<CardType> { CardType.Bloodhound, CardType.Adrenaline, CardType.Focus }),

                    Stage(2, CampaignAct.TavernHall, "luca", "Luca the Trickster", "Coin Gambler",
                        "Winks and slips three freed cards out of his sleeve.",
                        BotProfile.Easy, 3, false, 0,
                        new List<CardType>
                        {
                            CardType.CoinToss, CardType.MysticDraw, CardType.FortuneCookie,
                            CardType.DoubleOrNothing, CardType.FortuneBlast, CardType.Adrenaline
                        },
                        new List<CardType> { CardType.CoinToss, CardType.MysticDraw, CardType.FortuneCookie },
                        new List<CardType>
                        {
                            CardType.MinefieldScout, CardType.Sonar, CardType.Adrenaline,
                            CardType.MysticDraw, CardType.ManaSurge, CardType.Focus
                        }),

                    Stage(3, CampaignAct.TavernHall, "wulf", "Wulf the Woodsman", "Mine Tracker",
                        "Nods toward the staircase - the trail leads upstairs.",
                        BotProfile.Easy, 3, false, 0,
                        new List<CardType>
                        {
                            CardType.MinefieldScout, CardType.Sonar, CardType.Bloodhound,
                            CardType.ErosionDozer, CardType.Trebuchet, CardType.ManaSurge
                        },
                        new List<CardType> { CardType.MinefieldScout, CardType.Sonar, CardType.Trebuchet }),

                    Stage(4, CampaignAct.TavernHall, "gryz", "Gryz the Hoarder", "Scrap Goblin",
                        "Holds up torn blank card scraps swept from under the tables.",
                        BotProfile.Medium, 3, false, 0,
                        new List<CardType>
                        {
                            CardType.Scavenger, CardType.Recycler, CardType.Salvage,
                            CardType.Shield, CardType.Gravedigger, CardType.ManaFountain
                        },
                        new List<CardType> { CardType.Scavenger, CardType.Recycler, CardType.Shield },
                        new List<CardType>
                        {
                            CardType.Shield, CardType.Medic, CardType.Scavenger,
                            CardType.Recycler, CardType.Salvage, CardType.Purge
                        }),

                    Stage(5, CampaignAct.TavernHall, "gorn", "Blacksmith Gorn", "Act I Boss - Iron Guard",
                        "Shakes off the purple haze and warns that the door is sealed.",
                        BotProfile.Medium, 4, true, 2,
                        new List<CardType>
                        {
                            CardType.Trebuchet, CardType.TrebuchetAimer, CardType.Excavator,
                            CardType.Shield, CardType.PowerSurge, CardType.OpponentFlagErase
                        },
                        new List<CardType> { CardType.Trebuchet, CardType.Excavator, CardType.Shield }),

                    Stage(6, CampaignAct.UpperHall, "mara", "Mara the Herbalist", "Fog Alchemist",
                        "Pours out her sleeping brew and breaks free of the spell.",
                        BotProfile.Medium, 3, false, 0,
                        new List<CardType>
                        {
                            CardType.Smoke, CardType.ChaosFog, CardType.FogOfWar,
                            CardType.Medic, CardType.Purge, CardType.ManaFountain
                        },
                        new List<CardType> { CardType.Smoke, CardType.ChaosFog, CardType.Medic }),

                    Stage(7, CampaignAct.UpperHall, "vex", "Vex the Sparkmage", "Arcane Conduit",
                        "His arcs shift from cursed violet back to clear blue.",
                        BotProfile.Medium, 3, false, 0,
                        new List<CardType>
                        {
                            CardType.ZipZap, CardType.Overclock, CardType.Blackout,
                            CardType.ManaSurge, CardType.PowerSurge, CardType.Bloodhound
                        },
                        new List<CardType> { CardType.ZipZap, CardType.Overclock, CardType.Blackout },
                        new List<CardType>
                        {
                            CardType.ZipZap, CardType.Trebuchet, CardType.Excavator,
                            CardType.Overclock, CardType.PowerSurge, CardType.Blackout
                        }),

                    Stage(8, CampaignAct.UpperHall, "widow", "Frost Widow", "Ice Witch",
                        "The frost fades, revealing how long the upper hall stayed silent.",
                        BotProfile.Medium, 3, false, 0,
                        new List<CardType>
                        {
                            CardType.Frost, CardType.ThermalVision, CardType.Lockdown,
                            CardType.Sonar, CardType.Shield, CardType.Smoke
                        },
                        new List<CardType> { CardType.Frost, CardType.ThermalVision, CardType.Lockdown }),

                    Stage(9, CampaignAct.UpperHall, "vesper", "Vesper the Shade", "Deck Thief",
                        "Lifted three captive cards straight from the Judge's belt.",
                        BotProfile.Hard, 3, false, 0,
                        new List<CardType>
                        {
                            CardType.CardThief, CardType.SabotageDeck, CardType.OpponentFlagReshuffle,
                            CardType.HandScramble, CardType.OpponentFlagErase, CardType.MysticDraw
                        },
                        new List<CardType>
                        {
                            CardType.CardThief, CardType.SabotageDeck, CardType.OpponentFlagReshuffle
                        },
                        new List<CardType>
                        {
                            CardType.Smoke, CardType.Frost, CardType.CardThief,
                            CardType.SabotageDeck, CardType.OpponentFlagReshuffle, CardType.Lockdown
                        }),

                    Stage(10, CampaignAct.UpperHall, "kald", "Judge Kald", "Act II Boss - Iron Warden",
                        "Drops a cracked card bearing the Mentor's own portrait.",
                        BotProfile.Hard, 4, true, 3,
                        new List<CardType>
                        {
                            CardType.Embargo, CardType.Lockdown, CardType.Siphon,
                            CardType.Purge, CardType.Shield, CardType.Trebuchet
                        },
                        new List<CardType> { CardType.Embargo, CardType.Lockdown, CardType.Siphon }),

                    Stage(11, CampaignAct.CursedHall, "zola", "Zola the Bomber", "Cursed Pyromancer",
                        "Tried to blast the walls down to escape - now cheers you on.",
                        BotProfile.Hard, 4, false, 0,
                        new List<CardType>
                        {
                            CardType.CarpetBomb, CardType.MineCluster, CardType.OpponentBomb,
                            CardType.FortuneBlast, CardType.Trebuchet, CardType.Adrenaline
                        },
                        new List<CardType> { CardType.CarpetBomb, CardType.MineCluster, CardType.OpponentBomb }),

                    Stage(12, CampaignAct.CursedHall, "mort", "Mort the Gravedigger", "Keeper of Lost Cards",
                        "Unseals three forgotten relics from the Innkeeper's discard pile.",
                        BotProfile.Hard, 4, false, 0,
                        new List<CardType>
                        {
                            CardType.Gravedigger, CardType.BloodPact, CardType.SoulLink,
                            CardType.Medic, CardType.Scavenger, CardType.Siphon
                        },
                        new List<CardType> { CardType.Gravedigger, CardType.BloodPact, CardType.SoulLink },
                        new List<CardType>
                        {
                            CardType.CarpetBomb, CardType.MineCluster, CardType.OpponentBomb,
                            CardType.Gravedigger, CardType.BloodPact, CardType.SoulLink
                        }),

                    Stage(13, CampaignAct.CursedHall, "orin", "Orin the Weaver", "Blind Stargazer",
                        "Foresaw the final duel and points toward the sanctum altar.",
                        BotProfile.Hard, 4, false, 0,
                        new List<CardType>
                        {
                            CardType.DimensionRift, CardType.ChainReaction, CardType.ChaosDiamond,
                            CardType.ChaosScout, CardType.ZipZap, CardType.ManaFountain
                        },
                        new List<CardType> { CardType.DimensionRift, CardType.ChainReaction, CardType.ChaosDiamond }),

                    Stage(14, CampaignAct.CursedHall, "mirror", "Your Mirror", "Shadow Double",
                        "Breaking your card-bound twin shatters the Innkeeper's snare.",
                        BotProfile.Hard, 4, false, 0,
                        new List<CardType>
                        {
                            CardType.MirrorMatch, CardType.HandScramble, CardType.CardThief,
                            CardType.SabotageDeck, CardType.Smoke, CardType.Shield
                        },
                        new List<CardType> { CardType.MirrorMatch, CardType.HandScramble, CardType.CardThief },
                        new List<CardType>
                        {
                            CardType.DimensionRift, CardType.ChainReaction, CardType.MirrorMatch,
                            CardType.ChaosDiamond, CardType.Embargo, CardType.Siphon
                        }),

                    Stage(15, CampaignAct.CursedHall, "innkeeper", "The Innkeeper", "Final Boss - Deck Master",
                        "His cursed deck shatters in golden light, freeing every prisoner.",
                        BotProfile.Hard, 5, true, 4,
                        new List<CardType>
                        {
                            CardType.ChainReaction, CardType.DimensionRift, CardType.SoulLink,
                            CardType.Blackout, CardType.Lockdown, CardType.Trebuchet_Max
                        },
                        new List<CardType> { CardType.ChainReaction, CardType.DimensionRift, CardType.SoulLink }),
                }
            };
        }

        private static CampaignStageConfig Stage(
            int id,
            CampaignAct act,
            string portraitKey,
            string opponentName,
            string archetype,
            string freedHint,
            BotProfile botProfile,
            int opponentHealth,
            bool isBoss,
            int cutsceneAfterId,
            List<CardType> deck,
            List<CardType> highlightCards,
            List<CardType> rewardPool = null)
        {
            return new CampaignStageConfig
            {
                Id = id,
                Act = act,
                PortraitKey = portraitKey,
                OpponentName = opponentName,
                Archetype = archetype,
                FreedHint = freedHint,
                BotProfile = botProfile,
                OpponentHealth = opponentHealth,
                IsBoss = isBoss,
                CutsceneAfterId = cutsceneAfterId,
                Deck = deck,
                HighlightCards = highlightCards,
                RewardPool = rewardPool ?? new List<CardType>()
            };
        }
    }
}
