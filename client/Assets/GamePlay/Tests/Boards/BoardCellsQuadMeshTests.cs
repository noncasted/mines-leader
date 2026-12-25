using System;
using GamePlay.Boards;
using NUnit.Framework;
using UnityEngine;
using Object = UnityEngine.Object;

namespace GamePlay.Tests;

public class BoardCellsQuadMeshTests
{
    private Mesh _mesh;

    [SetUp]
    public void SetUp()
    {
        _mesh = new Mesh();
    }

    [TearDown]
    public void TearDown()
    {
        if (_mesh != null)
            Object.DestroyImmediate(_mesh);
    }

    [Test]
    public void Constructor_NullMesh_Throws()
    {
        Assert.Throws<ArgumentNullException>(() => new BoardCellsQuadMesh(null));
    }

    [Test]
    public void Add_WritesQuadVerticesIndicesUvsColorsAndBounds()
    {
        var quadMesh = new BoardCellsQuadMesh(_mesh);
        var uv = new Rect(0.25f, 0.5f, 0.5f, 0.25f);

        quadMesh.Begin();
        quadMesh.Add(new Vector2(2f, 3f), 0.5f, uv);
        quadMesh.End();

        Assert.AreEqual(1, quadMesh.Count);
        Assert.AreEqual(4, _mesh.vertexCount);
        Assert.AreEqual(6, _mesh.GetIndices(0).Length);

        var vertices = _mesh.vertices;
        Assert.AreEqual(new Vector3(1.5f, 2.5f, 0f), vertices[0]);
        Assert.AreEqual(new Vector3(1.5f, 3.5f, 0f), vertices[1]);
        Assert.AreEqual(new Vector3(2.5f, 3.5f, 0f), vertices[2]);
        Assert.AreEqual(new Vector3(2.5f, 2.5f, 0f), vertices[3]);

        var uvs = _mesh.uv;
        Assert.AreEqual(new Vector2(0.25f, 0.5f), uvs[0]);
        Assert.AreEqual(new Vector2(0.25f, 0.75f), uvs[1]);
        Assert.AreEqual(new Vector2(0.75f, 0.75f), uvs[2]);
        Assert.AreEqual(new Vector2(0.75f, 0.5f), uvs[3]);

        var white = new Color32(255, 255, 255, 255);
        var colors = _mesh.colors32;
        for (var i = 0; i < 4; i++)
            Assert.AreEqual(white, colors[i]);

        Assert.AreEqual(new Vector3(2f, 3f, 0f), _mesh.bounds.center);
        Assert.AreEqual(new Vector3(1f, 1f, 0f), _mesh.bounds.size);
    }

    [Test]
    public void BeginEnd_ZeroQuads_ClearsMeshAndBounds()
    {
        var quadMesh = new BoardCellsQuadMesh(_mesh);
        var uv = new Rect(0f, 0f, 1f, 1f);

        quadMesh.Begin();
        quadMesh.Add(Vector2.zero, 0.5f, uv);
        quadMesh.End();

        quadMesh.Begin();
        quadMesh.End();

        Assert.AreEqual(0, quadMesh.Count);
        Assert.AreEqual(0, _mesh.vertexCount);
        Assert.AreEqual(0, _mesh.GetIndices(0).Length);
        Assert.AreEqual(default(Bounds), _mesh.bounds);
    }

    [Test]
    public void ShrinkAndGrow_UpdatesVertexAndIndexCounts()
    {
        var quadMesh = new BoardCellsQuadMesh(_mesh);
        var uv = new Rect(0f, 0f, 1f, 1f);

        quadMesh.Begin();
        for (var i = 0; i < 10; i++)
            quadMesh.Add(new Vector2(i, 0f), 0.5f, uv);
        quadMesh.End();
        Assert.AreEqual(40, _mesh.vertexCount);
        Assert.AreEqual(60, _mesh.GetIndices(0).Length);

        quadMesh.Begin();
        quadMesh.Add(new Vector2(0f, 0f), 0.5f, uv);
        quadMesh.Add(new Vector2(2f, 0f), 0.5f, uv);
        quadMesh.End();
        Assert.AreEqual(8, _mesh.vertexCount);
        Assert.AreEqual(12, _mesh.GetIndices(0).Length);

        quadMesh.Begin();
        for (var i = 0; i < 5; i++)
            quadMesh.Add(new Vector2(i, 1f), 0.5f, uv);
        quadMesh.End();
        Assert.AreEqual(20, _mesh.vertexCount);
        Assert.AreEqual(30, _mesh.GetIndices(0).Length);
    }

    [Test]
    public void FullBoard256Quads_FitsInInitialCapacityWithoutResize()
    {
        var quadMesh = new BoardCellsQuadMesh(_mesh);
        var initialCapacity = quadMesh.Capacity;
        var uv = new Rect(0f, 0f, 0.5f, 0.5f);

        quadMesh.Begin();
        for (var x = 0; x < 16; x++)
        {
            for (var y = 0; y < 16; y++)
                quadMesh.Add(new Vector2(x, y), 0.5f, uv);
        }
        quadMesh.End();

        Assert.AreEqual(256, quadMesh.Count);
        Assert.AreEqual(initialCapacity, quadMesh.Capacity);
        Assert.AreEqual(1024, _mesh.vertexCount);
        Assert.AreEqual(1536, _mesh.GetIndices(0).Length);
    }
}
