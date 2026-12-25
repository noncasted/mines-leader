using System.Collections.Generic;
using Unity.Scripting.LifecycleManagement;

namespace Menu.Campaign;

[NoAutoStaticsCleanup]
public sealed class CampaignCutsceneCatalog
{
    public sealed class Beat
    {
        public Beat(string spriteKey, float durationSeconds, float panX, float zoomTo)
        {
            SpriteKey = spriteKey;
            DurationSeconds = durationSeconds;
            PanX = panX;
            ZoomTo = zoomTo;
        }

        public string SpriteKey { get; }
        public float DurationSeconds { get; }
        public float PanX { get; }
        public float ZoomTo { get; }
    }

    public sealed class Scene
    {
        public Scene(int id, string title, IReadOnlyList<Beat> beats)
        {
            Id = id;
            Title = title;
            Beats = beats;
        }

        public int Id { get; }
        public string Title { get; }
        public IReadOnlyList<Beat> Beats { get; }
    }

    private static readonly IReadOnlyDictionary<int, Scene> Scenes = new Dictionary<int, Scene>
    {
        [1] = new(1, "THE POSTER AND THE FIRST TABLE", new Beat[]
        {
            new("scene1_beat1", 3.6f, 8f, 1.03f),
            new("scene1_beat2", 3.8f, -6f, 1.04f),
            new("scene1_beat3", 3.4f, 0f, 1.02f),
        }),
        [2] = new(2, "AWAKENING IN THE HALL", new Beat[]
        {
            new("scene2_beat1", 3.6f, 6f, 1.03f),
            new("scene2_beat2", 4.0f, -6f, 1.04f),
            new("scene2_beat3", 3.4f, 4f, 1.02f),
        }),
        [3] = new(3, "THE MENTOR'S CARD", new Beat[]
        {
            new("scene3_beat1", 3.8f, -6f, 1.03f),
            new("scene3_beat2", 4.2f, 0f, 1.05f),
            new("scene3_beat3", 3.6f, 6f, 1.03f),
        }),
        [4] = new(4, "SHATTERED DECK AND DAWN", new Beat[]
        {
            new("scene4_beat1", 3.8f, 0f, 1.05f),
            new("scene4_beat2", 4.0f, 0f, 1.04f),
            new("scene4_beat3", 4.6f, 6f, 1.02f),
        }),
    };

    public bool TryGetScene(int cutsceneId, out Scene scene)
    {
        return Scenes.TryGetValue(cutsceneId, out scene);
    }
}
