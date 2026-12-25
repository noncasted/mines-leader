using System.Collections.Generic;
using Shared;
using UnityEngine;

namespace Menu.Campaign;

public sealed class CampaignArtCatalog
{
    private readonly Dictionary<string, Sprite> _portraits = new();
    private readonly Dictionary<string, Sprite> _cutscenes = new();
    private readonly Dictionary<CampaignAct, Texture2D> _actTiles = new();
    private Sprite _lantern;
    private Sprite _crown;

    public Sprite GetPortrait(string portraitKey)
    {
        if (string.IsNullOrEmpty(portraitKey))
            return null;

        if (_portraits.TryGetValue(portraitKey, out var cached))
            return cached;

        var sprite = Resources.Load<Sprite>($"Campaign/Portraits/{portraitKey}");
        _portraits[portraitKey] = sprite;
        return sprite;
    }

    public Sprite GetCutsceneBeat(string key)
    {
        if (_cutscenes.TryGetValue(key, out var cached))
            return cached;

        var sprite = Resources.Load<Sprite>($"Campaign/Cutscenes/{key}");
        _cutscenes[key] = sprite;
        return sprite;
    }

    public Texture2D GetActTile(CampaignAct act)
    {
        if (_actTiles.TryGetValue(act, out var cached))
            return cached;

        var index = act switch
        {
            CampaignAct.TavernHall => 1,
            CampaignAct.UpperHall => 2,
            CampaignAct.CursedHall => 3,
            _ => 1
        };

        var texture = Resources.Load<Texture2D>($"Campaign/UI/act{index}_tile");
        _actTiles[act] = texture;
        return texture;
    }

    public Sprite GetLantern()
    {
        _lantern ??= Resources.Load<Sprite>("Campaign/UI/lantern");
        return _lantern;
    }

    public Sprite GetCrown()
    {
        _crown ??= Resources.Load<Sprite>("Campaign/UI/crown");
        return _crown;
    }
}
