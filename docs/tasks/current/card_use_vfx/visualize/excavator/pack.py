# /// script
# dependencies = ["pillow>=12.1"]
# ///
"""Pack approved Excavator variant A (Core Auger) sprites into Unity atlas + .meta."""
from pathlib import Path
from PIL import Image
import render

REPO = Path(__file__).resolve().parents[6]
OUT_PNG = REPO / 'client/Assets/Art/Game/Vfx/Excavator.png'
OUT_META = REPO / 'client/Assets/Art/Game/Vfx/Excavator.png.meta'
ATLAS_GUID = '4a7c9e21b50d48638f12c6a9d3e4b701'

CELL = 40
COLS = 10
ROWS = 4  # 38 sprites used in 40 slots: 4 Auger + 1 Crest + 12 Debris + 8 Dust + 8 Spark + 6 Hit = 39? Wait: 4+1+12+8+8+6 = 39!


def centered(src):
    tile = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    render.paste_center(tile, src, CELL / 2, CELL / 2)
    return tile


def build_sprites():
    items = []
    for i, a_img in enumerate(render.AUGERS):
        items.append((f'Auger_{i}', centered(a_img)))
    items.append(('Crest_0', centered(render.CREST)))
    for i, db_img in enumerate(render.DEBRIS_EARTH):
        items.append((f'Debris_{i}', centered(db_img.resize((36, 30), Image.NEAREST))))
    for i, dk_img in enumerate(render.DUST_EARTH):
        items.append((f'Dust_{i}', centered(dk_img.resize((22, 12), Image.NEAREST))))
    for i, sp_img in enumerate(render.SPARK_CLINK):
        items.append((f'Spark_{i}', centered(sp_img.resize((28, 16), Image.NEAREST))))
    for i, hs_img in enumerate(render.HIT_SPARK):
        items.append((f'Hit_{i}', centered(hs_img.resize((20, 19), Image.NEAREST))))
    assert len(items) == 39, f'Expected 39, got {len(items)}'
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
        sid = f'{0x5e4d3c2b1a090000 + i:032x}'
        rects.append((name, x, y_unity, CELL, CELL, sid))
    atlas.save(OUT_PNG)
    write_meta(atlas_w, atlas_h, rects)
    print(f'Packed {len(rects)} sprites ({CELL}x{CELL}) into {OUT_PNG} ({atlas_w}x{atlas_h})')


if __name__ == '__main__':
    main()
