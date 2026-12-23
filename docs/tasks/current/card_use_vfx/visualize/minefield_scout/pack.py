# /// script
# dependencies = ["pillow>=12.1"]
# ///
"""Pack approved MinefieldScout variant A (Falcon Flyby) sprites into Unity atlas + .meta."""
from math import sin
from pathlib import Path
from PIL import Image, ImageDraw
import render

REPO = Path(__file__).resolve().parents[6]
OUT_PNG = REPO / 'client/Assets/Art/Game/Vfx/MinefieldScout.png'
OUT_META = REPO / 'client/Assets/Art/Game/Vfx/MinefieldScout.png.meta'
ATLAS_GUID = '8f2b6d41a93e407c9c51e8b32a7f6d14'

CELL = 32
COLS = 7
ROWS = 5  # 35 sprites: 4 Falcon + 1 Shadow + 4 Slip + 8 Ring + 6 Glint + 12 Feather = 35


def centered(src):
    tile = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    render.paste_center(tile, src, CELL / 2, CELL / 2)
    return tile


def make_shadow():
    tile = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.ellipse((8, 13, 24, 18), fill=render.P[36] + (105,))
    return tile


def make_slip(frame_idx):
    tile = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    for k in range(1, 6):
        tx = 28 - k * 5 - (frame_idx % 2)
        ty1 = 11 + ((k + frame_idx) % 2)
        ty2 = 21 - ((k + frame_idx) % 2)
        col = render.P[45] if k <= 2 else render.P[5]
        alpha = max(40, 210 - k * 30)
        d.line((tx, ty1, tx + 3, ty1), fill=col + (alpha,))
        d.line((tx, ty2, tx + 3, ty2), fill=col + (alpha,))
    return tile


def make_feather(age):
    tile = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    alpha = 255 if age < 8 else int(255 * (1 - (age - 8) / 4.0))
    for k in range(2):
        fx = 14 + (k * 5 - 2) - age * 0.45 + sin(age * 0.65 + k) * 2.5
        fy = 15 - age * 0.7 + (age * age) * 0.028
        col = render.P[45] if k == 0 else render.P[17]
        ix, iy = int(round(fx)), int(round(fy))
        if 0 <= ix < CELL - 1 and 0 <= iy < CELL:
            d.point((ix, iy), fill=col + (alpha,))
            d.point((ix + 1, iy), fill=render.P[43] + (alpha,))
    return tile


def build_sprites():
    items = []
    for i, f_img in enumerate(render.FALCONS):
        items.append((f'Falcon_{i}', centered(f_img)))
    items.append(('Shadow_0', make_shadow()))
    for i in range(4):
        items.append((f'Slip_{i}', make_slip(i)))
    for i, r_img in enumerate(render.RING_GOLD):
        items.append((f'Ring_{i}', centered(r_img.resize((30, 14), Image.NEAREST))))
    for i, h_img in enumerate(render.HIT_GOLD):
        items.append((f'Glint_{i}', centered(h_img.resize((20, 19), Image.NEAREST))))
    for i in range(12):
        items.append((f'Feather_{i}', make_feather(i)))
    assert len(items) == COLS * ROWS, f'Expected {COLS * ROWS}, got {len(items)}'
    return items


def write_meta(atlas_w, atlas_h, rects):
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
    items = build_sprites()
    atlas_w = COLS * CELL
    atlas_h = ROWS * CELL
    atlas = Image.new('RGBA', (atlas_w, atlas_h), (0, 0, 0, 0))
    rects = []
    for i, (name, tile) in enumerate(items):
        col = i % COLS
        row = i // COLS
        x = col * CELL
        y_top = row * CELL
        atlas.alpha_composite(tile, (x, y_top))
        y_unity = atlas_h - (y_top + CELL)
        sid = f'{0x7a1b2c3d4e5f0000 + i:032x}'
        rects.append((name, x, y_unity, CELL, CELL, sid))
    atlas.save(OUT_PNG)
    write_meta(atlas_w, atlas_h, rects)
    print(f'Packed {len(rects)} sprites ({CELL}x{CELL}) into {OUT_PNG} ({atlas_w}x{atlas_h})')


if __name__ == '__main__':
    main()
