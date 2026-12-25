using System;
using Global.Rendering;
using UnityEngine;

namespace GamePlay.Boards;

public sealed class BoardCellsQuadMesh : QuadMesh
{
    public BoardCellsQuadMesh(Mesh mesh) : base(mesh)
    {
    }

    private static readonly Color32 White = new(255, 255, 255, 255);

    private Vector2[] _uvs;
    private Color32[] _colors;

    public void Add(Vector2 center, float halfSize, Rect uvRect)
    {
        var first = AddQuad(
            center.x - halfSize,
            center.y - halfSize,
            center.x + halfSize,
            center.y + halfSize);

        _uvs[first] = new Vector2(uvRect.xMin, uvRect.yMin);
        _uvs[first + 1] = new Vector2(uvRect.xMin, uvRect.yMax);
        _uvs[first + 2] = new Vector2(uvRect.xMax, uvRect.yMax);
        _uvs[first + 3] = new Vector2(uvRect.xMax, uvRect.yMin);

        _colors[first] = White;
        _colors[first + 1] = White;
        _colors[first + 2] = White;
        _colors[first + 3] = White;
    }

    protected override void ResizeAttributes(int vertices)
    {
        Array.Resize(ref _uvs, vertices);
        Array.Resize(ref _colors, vertices);
    }

    protected override void SetAttributes(Mesh mesh, int vertices)
    {
        mesh.SetUVs(0, _uvs, 0, vertices, Flags);
        mesh.SetColors(_colors, 0, vertices, Flags);
    }
}
