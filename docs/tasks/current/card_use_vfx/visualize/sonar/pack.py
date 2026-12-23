# /// script
# dependencies = ["pillow>=12.1"]
# ///
"""Pack approved Sonar variant B (Radar Sweep) sprites into Unity atlas + .meta."""
from math import sin, cos, pi
from pathlib import Path
from PIL import Image, ImageDraw
import render

REPO = Path(__file__).resolve().parents[6]
OUT_PNG = REPO / 'client/Assets/Art/Game/Vfx/Sonar.png'
OUT_META = REPO / 'client/Assets/Art/Game/Vfx/Sonar.png.meta'
ATLAS_GUID = '6c8e2a49d13f47b59a04c8e1f3b7d265'

RADAR_SIZE = 96
SMALL_SIZE = 24
ATLAS_W = 216
ATLAS_H = 120


def make_grid():
    """96x96 circular phosphor-lime tactical radar grid with 3 rings and crosshairs."""
    img = Image.new('RGBA', (RADAR_SIZE, RADAR_SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = RADAR_SIZE // 2, RADAR_SIZE // 2
    max_r = 44
    d.ellipse((cx - max_r, cy - max_r, cx + max_r, cy + max_r), fill=render.P[6] + (64,))
    for frac in (0.45, 0.78, 1.0):
        rr = int(round(max_r * frac))
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=render.P[8] + (185,))
    d.line((cx - max_r, cy, cx + max_r, cy), fill=render.P[7] + (100,))
    d.line((cx, cy - max_r, cx, cy + max_r), fill=render.P[7] + (100,))
    return img


def make_beam():
    """96x96 phosphor-lime radar beam pointing straight UP (12 o'clock) with 45 deg trailing wedge."""
    img = Image.new('RGBA', (RADAR_SIZE, RADAR_SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = RADAR_SIZE // 2, RADAR_SIZE // 2
    max_r = 44
    lead_ang = -pi / 2  # 12 o'clock (Y-down image space)
    for step in range(1, 15):
        a = lead_ang - step * 0.055
        col = render.P[10] if step < 4 else (render.P[9] if step < 9 else render.P[8])
        alp = max(18, int((1.0 - step / 15.0) * 165))
        ex = cx + int(round(cos(a) * max_r))
        ey = cy + int(round(sin(a) * max_r))
        d.line((cx, cy, ex, ey), fill=col + (alp,))
    # Razor-bright leading ray pointing UP
    d.line((cx, cy, cx, cy - max_r), fill=render.P[11] + (255,))
    d.point((cx, cy), fill=render.P[45] + (255,))
    d.point((cx, cy - max_r), fill=render.P[45] + (255,))
    return img


def make_bracket(pad, col_idx):
    """24x24 locking corner reticle brackets."""
    img = Image.new('RGBA', (SMALL_SIZE, SMALL_SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = SMALL_SIZE // 2, SMALL_SIZE // 2
    col = render.P[col_idx] + (255,)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx, by = cx + sx * pad, cy + sy * pad
            d.line((bx, by, bx - sx * 2, by), fill=col)
            d.line((bx, by, bx, by - sy * 2), fill=col)
    return img


def centered_small(src):
    tile = Image.new('RGBA', (SMALL_SIZE, SMALL_SIZE), (0, 0, 0, 0))
    render.paste_center(tile, src, SMALL_SIZE / 2, SMALL_SIZE / 2)
    return tile


def write_meta(rects):
    lines = [
        'fileFormatVersion: 2',
        f'guid: {ATLAS_GUID}',
        'TextureImporter:',
        '  internalIDToNameTable:',
    ]
    for i, (name, _, _, _, _, _) in enumerate(rects):
        fid = 21300000 + i * 2
        lines += [
            '  - first:',
            f'      213: {fid}',
            f'    second: {name}',
        ]
    lines += [
        '  externalObjects: {}',
        '  serializedVersion: 13',
        '  mipmaps:',
        '    mipMapMode: 0',
        '    enableMipMap: 0',
        '    sRGBTexture: 1',
        '    linearTexture: 0',
        '    fadeOut: 0',
        '    borderMipMap: 0',
        '    mipMapsPreserveCoverage: 0',
        '    alphaTestReferenceValue: 0.5',
        '    mipMapFadeDistanceStart: 1',
        '    mipMapFadeDistanceEnd: 3',
        '  bumpmap:',
        '    convertToNormalMap: 0',
        '    externalNormalMap: 0',
        '    heightScale: 0.25',
        '    normalMapFilter: 0',
        '    flipGreenChannel: 0',
        '  isReadable: 0',
        '  streamingMipmaps: 0',
        '  streamingMipmapsPriority: 0',
        '  vTOnly: 0',
        '  ignoreMipmapLimit: 0',
        '  grayScaleToAlpha: 0',
        '  generateCubemap: 6',
        '  cubemapConvolution: 0',
        '  seamlessCubemap: 0',
        '  textureFormat: 1',
        '  maxTextureSize: 2048',
        '  textureSettings:',
        '    serializedVersion: 2',
        '    filterMode: 0',
        '    aniso: 1',
        '    mipBias: 0',
        '    wrapU: 1',
        '    wrapV: 1',
        '    wrapW: 1',
        '  nPOTScale: 0',
        '  lightmap: 0',
        '  compressionQuality: 50',
        '  spriteMode: 2',
        '  spriteExtrude: 1',
        '  spriteMeshType: 1',
        '  alignment: 0',
        '  spritePivot: {x: 0.5, y: 0.5}',
        '  spritePixelsToUnits: 12',
        '  spriteBorder: {x: 0, y: 0, z: 0, w: 0}',
        '  spriteGenerateFallbackPhysicsShape: 0',
        '  alphaUsage: 1',
        '  alphaIsTransparency: 1',
        '  spriteTessellationDetail: -1',
        '  textureType: 8',
        '  textureShape: 1',
        '  singleChannelComponent: 0',
        '  flipbookRows: 1',
        '  flipbookColumns: 1',
        '  maxTextureSizeSet: 0',
        '  compressionQualitySet: 0',
        '  textureFormatSet: 0',
        '  ignorePngGamma: 0',
        '  applyGammaDecoding: 0',
        '  swizzle: 50462976',
        '  cookieLightType: 0',
        '  platformSettings:',
        '  - serializedVersion: 4',
        '    buildTarget: DefaultTexturePlatform',
        '    maxTextureSize: 2048',
        '    resizeAlgorithm: 0',
        '    textureFormat: -1',
        '    textureCompression: 0',
        '    compressionQuality: 50',
        '    crunchedCompression: 0',
        '    allowsAlphaSplitting: 0',
        '    overridden: 0',
        '    ignorePlatformSupport: 0',
        '    androidETC2FallbackOverride: 0',
        '    forceMaximumCompressionQuality_BC6H_BC7: 0',
        '  spriteSheet:',
        '    serializedVersion: 2',
        '    sprites:',
    ]
    for i, (name, x, y_unity, w, h, sid) in enumerate(rects):
        lines += [
            '    - serializedVersion: 2',
            f'      name: {name}',
            '      rect:',
            '        serializedVersion: 2',
            f'        x: {x}',
            f'        y: {y_unity}',
            f'        width: {w}',
            f'        height: {h}',
            '      alignment: 0',
            '      pivot: {x: 0.5, y: 0.5}',
            '      border: {x: 0, y: 0, z: 0, w: 0}',
            '      customData: ',
            '      outline: []',
            '      physicsShape: []',
            '      tessellationDetail: -1',
            '      bones: []',
            f'      spriteID: {sid}',
            f'      internalID: {21300000 + i * 2}',
            '      vertices: []',
            '      indices: ',
            '      edges: []',
            '      weights: []',
        ]
    lines += [
        '    outline: []',
        '    customData: ',
        '    physicsShape: []',
        '    bones: []',
        '    spriteID: ',
        '    internalID: 0',
        '    vertices: []',
        '    indices: ',
        '    edges: []',
        '    weights: []',
        '    secondaryTextures: []',
        '    nameFileIdTable:',
    ]
    for i, (name, _, _, _, _, _) in enumerate(rects):
        lines.append(f'      {name}: {21300000 + i * 2}')
    lines += [
        '  mipmapLimitGroupName: ',
        '  pSDRemoveMatte: 0',
        '  userData: ',
        '  assetBundleName: ',
        '  assetBundleVariant: ',
    ]
    OUT_META.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def main():
    atlas = Image.new('RGBA', (ATLAS_W, ATLAS_H), (0, 0, 0, 0))
    entries = [
        ('Grid_0', make_grid(), 0, 0, RADAR_SIZE, RADAR_SIZE),
        ('Beam_0', make_beam(), RADAR_SIZE, 0, RADAR_SIZE, RADAR_SIZE),
        ('Bracket_0', make_bracket(7, 45), 0, RADAR_SIZE, SMALL_SIZE, SMALL_SIZE),
        ('Bracket_1', make_bracket(5, 11), 24, RADAR_SIZE, SMALL_SIZE, SMALL_SIZE),
        ('Bracket_2', make_bracket(5, 9), 48, RADAR_SIZE, SMALL_SIZE, SMALL_SIZE),
    ]
    for i, blip in enumerate(render.HIT_LIME):
        entries.append((f'Blip_{i}', centered_small(blip.resize((20, 19), Image.NEAREST)), 72 + i * SMALL_SIZE, RADAR_SIZE, SMALL_SIZE, SMALL_SIZE))

    rects = []
    for i, (name, tile, x, y_top, w, h) in enumerate(entries):
        atlas.alpha_composite(tile, (x, y_top))
        y_unity = ATLAS_H - (y_top + h)
        sid = f'{0x4c3b2a1908f70000 + i:032x}'
        rects.append((name, x, y_unity, w, h, sid))

    atlas.save(OUT_PNG)
    write_meta(rects)
    print(f'Packed {len(rects)} sprites into {OUT_PNG} ({ATLAS_W}x{ATLAS_H})')


if __name__ == '__main__':
    main()
