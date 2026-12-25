using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Menu.Campaign;

public sealed class CampaignUiFactory
{
    public CampaignUiFactory(TMP_FontAsset font)
    {
        _font = font;
    }

    public static readonly Color Ink0 = Rgb(9, 10, 20);
    public static readonly Color Ink1 = Rgb(16, 20, 31);
    public static readonly Color PanelBg = Rgb(21, 29, 40);
    public static readonly Color PanelAlt = Rgb(32, 46, 55);
    public static readonly Color BorderDim = Rgb(57, 74, 80);
    public static readonly Color SteelText = Rgb(168, 181, 178);
    public static readonly Color WhiteText = Rgb(235, 237, 233);
    public static readonly Color Gold = Rgb(232, 193, 112);
    public static readonly Color GoldDark = Rgb(136, 75, 43);
    public static readonly Color Green = Rgb(117, 167, 67);
    public static readonly Color GreenDark = Rgb(37, 86, 46);
    public static readonly Color Crimson = Rgb(207, 87, 60);
    public static readonly Color Violet = Rgb(162, 62, 140);
    public static readonly Color VioletDark = Rgb(64, 39, 81);
    public static readonly Color BurgDark = Rgb(65, 29, 49);

    private readonly TMP_FontAsset _font;

    public RectTransform CreateRect(string name, Transform parent)
    {
        var go = new GameObject(name, typeof(RectTransform));
        var rect = (RectTransform)go.transform;
        rect.SetParent(parent, false);
        return rect;
    }

    public Image CreatePanel(string name, Transform parent, Color color)
    {
        var rect = CreateRect(name, parent);
        var image = rect.gameObject.AddComponent<Image>();
        image.color = color;
        return image;
    }

    public Image CreateBorderedPanel(string name, Transform parent, Color fill, Color border, float borderPx = 2f)
    {
        var outer = CreatePanel(name, parent, border);
        var inner = CreatePanel("Fill", outer.transform, fill);
        Stretch(inner.rectTransform, borderPx, borderPx, borderPx, borderPx);
        return outer;
    }

    public TMP_Text CreateText(
        string name,
        Transform parent,
        string content,
        float fontSize,
        Color color,
        TextAlignmentOptions align = TextAlignmentOptions.Left)
    {
        var rect = CreateRect(name, parent);
        var text = rect.gameObject.AddComponent<TextMeshProUGUI>();
        text.font = _font;
        text.text = content;
        text.fontSize = fontSize;
        text.color = color;
        text.alignment = align;
        text.raycastTarget = false;
        return text;
    }

    public Button CreateButton(
        string name,
        Transform parent,
        string label,
        Color fill,
        Color border,
        Color textColor,
        float fontSize,
        out TMP_Text labelText)
    {
        var outer = CreatePanel(name, parent, border);
        var inner = CreatePanel("Fill", outer.transform, fill);
        Stretch(inner.rectTransform, 3f, 3f, 3f, 3f);

        var button = outer.gameObject.AddComponent<Button>();
        button.targetGraphic = inner;

        labelText = CreateText("Label", inner.transform, label, fontSize, textColor, TextAlignmentOptions.Center);
        Stretch(labelText.rectTransform);
        return button;
    }

    public static void Stretch(
        RectTransform rect,
        float left = 0f,
        float bottom = 0f,
        float right = 0f,
        float top = 0f)
    {
        rect.anchorMin = Vector2.zero;
        rect.anchorMax = Vector2.one;
        rect.offsetMin = new Vector2(left, bottom);
        rect.offsetMax = new Vector2(-right, -top);
    }

    public static Color Rgb(byte r, byte g, byte b, byte a = 255)
    {
        return new Color32(r, g, b, a);
    }
}
