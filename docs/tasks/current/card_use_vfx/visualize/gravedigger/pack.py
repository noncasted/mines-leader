# /// script
# dependencies = ["pillow>=12.1"]
# ///
"""Pack approved Gravedigger variant A (Fresh Mound) VFX frames into Unity atlas + .meta."""
from math import sin, pi
from pathlib import Path
from PIL import Image
import render

REPO = Path(__file__).resolve().parents[6]
OUT_PNG = REPO / 'client/Assets/Art/Game/Vfx/Gravedigger.png'
OUT_META = REPO / 'client/Assets/Art/Game/Vfx/Gravedigger.png.meta'
ATLAS_GUID = '7c3e4f9a2b814d60a5f1c8e3d902b471'

# Omit the study's 5-frame drop lead-in (f=0..4) and empty trailing frame (f=55).
# CardDropMotion already plays before Sync runs, so the mound rises immediately on frame 0.
START_FRAME = 5
END_FRAME = 55  # exclusive -> 50 active frames (5..54)
DIG_COUNT = 20  # study frames 5..24 (0.80 s at 25 fps)
SETTLE_COUNT = (END_FRAME - START_FRAME) - DIG_COUNT  # study frames 25..54 (30 frames, 1.20 s)

# Fixed sprite cell centered horizontally on CX, vertically anchored around CY_GRAVE - 10
CELL_W = 96
CELL_H = 84
ANCHOR_X = render.CX
ANCHOR_Y = render.CY_GRAVE - 10
COLS = 10
ROWS = 5  # 10 * 5 = 50 active frames


def render_vfx_only(f):
    """Render ONLY the Gravedigger A VFX sprites (no backdrop, no played/recovered cards)."""
    canvas = Image.new('RGBA', (render.W, render.H), (0, 0, 0, 0))
    cx, cy = render.CX, render.CY_GRAVE

    # Mound rise/sink factor (identical to render.render_variant_a)
    if f < 4:
        mound_t = 0.0
    elif f < 11:
        mound_t = render.ease_out((f - 4) / 7)
    elif f < 42:
        mound_t = 1.0
    elif f < 49:
        mound_t = 1.0 - render.ease_in_out((f - 42) / 7)
    else:
        mound_t = 0.0

    trench = 0.0
    if 15 <= f < 22:
        trench = 0.55 * render.ease_out((f - 15) / 4)
    elif 22 <= f < 44:
        trench = 0.55 + 0.45 * render.ease_out((f - 22) / 5)
    elif 44 <= f < 52:
        trench = max(0.0, 1.0 - (f - 44) / 6)

    shake_x = 1 if f in (14, 22) else (-1 if f in (15, 23) else 0)

    # 1. Tombstone behind mound
    if mound_t > 0.05:
        ts = render.TOMBSTONE.rotate(8, resample=Image.NEAREST, expand=True)
        ts_vis = render.crop_vertical_reveal(ts, mound_t)
        ts_y = cy + 4 - int(mound_t * 15)
        render.paste_center(canvas, ts_vis, cx - 18 + shake_x, ts_y)

    # 2. Earthen mound with carved trench
    if mound_t > 0.05:
        mound = render.make_mound(trench)
        m_vis = render.crop_vertical_reveal(mound, mound_t)
        m_y = cy + 14 - int(mound_t * 8)
        render.paste_center(canvas, m_vis, cx + shake_x, m_y)

    # 3. Animated shovel (two digs: f=10..18, f=19..27)
    if 10 <= f <= 27:
        if f <= 18:
            lt = (f - 10) / 8.0
            if lt < 0.45:
                k = render.ease_out(lt / 0.45)
                sx = cx + 20 - k * 14
                sy = cy - 24 + k * 20
                ang = 28 - k * 12
            else:
                k = render.ease_out((lt - 0.45) / 0.55)
                sx = cx + 6 + k * 14
                sy = cy - 4 - sin(k * pi) * 14
                ang = 16 + k * 42
        else:
            lt = (f - 19) / 8.0
            if lt < 0.35:
                k = render.ease_out(lt / 0.35)
                sx = cx + 18 - k * 16
                sy = cy - 22 + k * 21
                ang = 22 - k * 10
            else:
                k = render.ease_out((lt - 0.35) / 0.65)
                sx = cx + 2 + k * 22
                sy = cy - 1 - sin(k * pi) * 18 - k * 10
                ang = 12 + k * 58
        sh = render.SHOVEL.rotate(ang, resample=Image.NEAREST, expand=True)
        sh_alpha = 255 if f < 25 else int(255 * (1 - (f - 25) / 3.0))
        render.paste_center(canvas, sh, sx, sy, alpha=sh_alpha)

    # 4. Earth debris bursts on digs & card eruption
    for start_d, ox, oy in [(14, 4, -4), (22, -2, -4), (25, 0, 5)]:
        idx = f - start_d
        if 0 <= idx < len(render.DEBRIS_EARTH):
            render.paste_center(canvas, render.DEBRIS_EARTH[idx], cx + ox, cy + oy)

    # 5. Dust kicks & settling dust cloud
    for start_k, ox, oy in [(6, 0, 8), (15, 6, 4), (45, 0, 8)]:
        idx = f - start_k
        if 0 <= idx < len(render.DUST_EARTH):
            render.paste_center(canvas, render.DUST_EARTH[idx], cx + ox, cy + oy)
    if 46 <= f < 46 + len(render.LAND_DUST_EARTH):
        render.paste_center(canvas, render.LAND_DUST_EARTH[f - 46], cx, cy + 6)

    # Crop fixed 96x84 cell around (ANCHOR_X, ANCHOR_Y)
    x0 = ANCHOR_X - CELL_W // 2
    y0 = ANCHOR_Y - CELL_H // 2
    bbox = canvas.getbbox()
    if bbox:
        if bbox[0] < x0 or bbox[1] < y0 or bbox[2] > x0 + CELL_W or bbox[3] > y0 + CELL_H:
            raise ValueError(f'Frame {f} bbox {bbox} exceeds cell ({x0}, {y0}, {x0 + CELL_W}, {y0 + CELL_H})')
    return canvas.crop((x0, y0, x0 + CELL_W, y0 + CELL_H))


def sprite_name(i):
    if i < DIG_COUNT:
        return f'Dig_{i}'
    return f'Settle_{i - DIG_COUNT}'


def write_meta(atlas_w, atlas_h, rects):
    """Write Unity TextureImporter .meta with exact Multiple Sprite slicing at 12 PPU, Point filter."""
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
        # Pivot at grave anchor: (0.5, (CELL_H/2 - 10) / CELL_H) = (0.5, 32/84 = 0.3809524)
        # In Unity Y-up: ANCHOR_Y is 10 px ABOVE CY_GRAVE, so CY_GRAVE is 10 px BELOW cell center -> y = 32 px from bottom!
        pivot_y = (CELL_H / 2 - 10) / CELL_H
        lines += [
            '    - serializedVersion: 2',
            f'      name: {name}',
            '      rect:',
            '        serializedVersion: 2',
            f'        x: {x}',
            f'        y: {y_unity}',
            f'        width: {w}',
            f'        height: {h}',
            '      alignment: 9',
            f'      pivot: {{x: 0.5, y: {pivot_y:.7f}}}',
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
    atlas_w = COLS * CELL_W
    atlas_h = ROWS * CELL_H
    atlas = Image.new('RGBA', (atlas_w, atlas_h), (0, 0, 0, 0))
    rects = []
    for i, study_f in enumerate(range(START_FRAME, END_FRAME)):
        frame = render_vfx_only(study_f)
        col = i % COLS
        row = i // COLS
        x = col * CELL_W
        y_top = row * CELL_H
        atlas.alpha_composite(frame, (x, y_top))
        y_unity = atlas_h - (y_top + CELL_H)
        sid = f'{0x91a2b3c4d5e60000 + i:032x}'
        rects.append((sprite_name(i), x, y_unity, CELL_W, CELL_H, sid))
    atlas.save(OUT_PNG)
    write_meta(atlas_w, atlas_h, rects)
    print(f'Packed {len(rects)} sprites ({CELL_W}x{CELL_H}) into {OUT_PNG} ({atlas_w}x{atlas_h})')


if __name__ == '__main__':
    main()
