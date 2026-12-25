Shader "Game/UI/MenuLivingDiamond"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1, 1, 1, 1)

        _BaseInk0 ("Base Ink 0 (Deepest)", Color) = (0.03529412, 0.03921569, 0.07843138, 1)
        _BaseInk1 ("Base Ink 1 (Mid)", Color) = (0.06274510, 0.07843138, 0.12156863, 1)
        _BaseInk2 ("Base Ink 2 (Glow)", Color) = (0.09019608, 0.12549020, 0.21960784, 1)

        _ThreadDim ("Thread Dim", Color) = (0.08235294, 0.11372549, 0.15686275, 1)
        _ThreadMid ("Thread Primary", Color) = (0.14509805, 0.22745098, 0.36862746, 1)
        _ThreadAlt ("Thread Secondary", Color) = (0.25098040, 0.15294118, 0.31764707, 1)
        _ThreadHigh ("Thread Highlight", Color) = (0.22352941, 0.29019610, 0.31372550, 1)

        _PipColor ("Diamond Center Pip", Color) = (0.30196080, 0.16862746, 0.19607843, 1)
        _NodeColor ("Diamond Crossing Node", Color) = (0.22352941, 0.29019610, 0.31372550, 1)
        _FoundColor ("Match Found Pulse Color", Color) = (0.74509805, 0.46666667, 0.16862746, 1)

        _GridHeight ("Native Pixel Height", Float) = 288
        _TileSize ("Diamond Tile Size (px)", Float) = 24
        _BaseSpeed ("Idle Wave Speed", Float) = 1.0472

        _UseExternalPhase ("Use External Phase", Float) = 0
        _Phase ("Wave Phase", Float) = 0
        _SearchPhase ("Search Ripple Phase", Float) = 0
        _SearchBlend ("Search Blend", Range(0, 1)) = 0
        _FoundPulse ("Match Found Pulse", Range(0, 1)) = 0

        [HideInInspector] _StencilComp ("Stencil Comparison", Float) = 8
        [HideInInspector] _Stencil ("Stencil ID", Float) = 0
        [HideInInspector] _StencilOp ("Stencil Operation", Float) = 0
        [HideInInspector] _StencilWriteMask ("Stencil Write Mask", Float) = 255
        [HideInInspector] _StencilReadMask ("Stencil Read Mask", Float) = 255
        [HideInInspector] _ColorMask ("Color Mask", Float) = 15
    }

    SubShader
    {
        Tags
        {
            "Queue" = "Transparent"
            "IgnoreProjector" = "True"
            "RenderType" = "Transparent"
            "PreviewType" = "Plane"
            "CanUseSpriteAtlas" = "True"
        }

        Stencil
        {
            Ref [_Stencil]
            Comp [_StencilComp]
            Pass [_StencilOp]
            ReadMask [_StencilReadMask]
            WriteMask [_StencilWriteMask]
        }

        Cull Off
        Lighting Off
        ZWrite Off
        ZTest [unity_GUIZTestMode]
        Blend SrcAlpha OneMinusSrcAlpha
        ColorMask [_ColorMask]

        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag

            #include "Assets/Common/Rendering/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half4 _BaseInk0;
                half4 _BaseInk1;
                half4 _BaseInk2;
                half4 _ThreadDim;
                half4 _ThreadMid;
                half4 _ThreadAlt;
                half4 _ThreadHigh;
                half4 _PipColor;
                half4 _NodeColor;
                half4 _FoundColor;
                float _GridHeight;
                float _TileSize;
                float _BaseSpeed;
                float _UseExternalPhase;
                float _Phase;
                float _SearchPhase;
                float _SearchBlend;
                float _FoundPulse;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
                half4 color : COLOR;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half4 color : COLOR;
            };

            float PosMod(float a, float m)
            {
                return a - m * floor(a / m);
            }

            float Bayer4(float2 pix)
            {
                int x = (int)pix.x & 3;
                int y = (int)pix.y & 3;
                int x0 = x & 1;
                int x1 = (x >> 1) & 1;
                int y0 = y & 1;
                int y1 = (y >> 1) & 1;
                int b = ((x0 ^ y0) << 3) | (y0 << 2) | ((x1 ^ y1) << 1) | y1;
                return (float)b / 16.0 - 0.5;
            }

            half3 Dither3(float val, half3 c0, half3 c1, half3 c2, float bayer, float strength)
            {
                float s = saturate(val) * 2.0 + bayer * strength;
                float idx = floor(s + 0.5);
                half3 r = c0;
                r = (idx >= 0.5 && idx < 1.5) ? c1 : r;
                r = (idx >= 1.5) ? c2 : r;
                return r;
            }

            half3 Dither4(float val, half3 c0, half3 c1, half3 c2, half3 c3, float bayer, float strength)
            {
                float s = saturate(val) * 3.0 + bayer * strength;
                float idx = floor(s + 0.5);
                half3 r = c0;
                r = (idx >= 0.5 && idx < 1.5) ? c1 : r;
                r = (idx >= 1.5 && idx < 2.5) ? c2 : r;
                r = (idx >= 2.5) ? c3 : r;
                return r;
            }

            Varyings vert(Attributes input)
            {
                Varyings output;
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.color = input.color * _Color;
                return output;
            }

            half4 frag(Varyings input) : SV_Target
            {
                float screenW = max(_ScreenParams.x, 1.0);
                float screenH = max(_ScreenParams.y, 1.0);
                float aspect = screenW / screenH;
                float gridH = max(_GridHeight, 1.0);
                float gridW = max(round(gridH * aspect), 1.0);

                float2 screenUV = input.positionCS.xy / float2(screenW, screenH);
                float2 pix = floor(screenUV * float2(gridW, gridH));
                float2 uv = (pix + 0.5) / float2(gridW, gridH);
                float2 pos = float2((uv.x * 2.0 - 1.0) * aspect, uv.y * 2.0 - 1.0);

                float bayer = Bayer4(pix);
                float th = (_UseExternalPhase > 0.5) ? _Phase : (_Time.y * _BaseSpeed);

                float r = length(float2(pos.x * 0.58, pos.y * 0.85));
                float vig = clamp(1.06 - 0.34 * pow(max(r, 0.0001), 1.35), 0.34, 1.0);

                // Animated low-contrast Bayer-dithered dark gradient beneath the diamond weave
                float gradDrift = 0.5 + 0.5 * sin(pos.x * 1.15 + pos.y * 0.85 - th * 0.85 + 0.45 * cos(pos.y * 1.4 + th * 0.6));
                float wave = 0.5 + 0.5 * sin(pos.x * 1.7 + pos.y * 1.1 - th + 0.5 * sin(pos.y * 2.2 + th));
                float wave2 = 0.5 + 0.5 * cos(pos.x * 1.1 - pos.y * 1.6 + th);

                // Gentle outward scanning ripple mixed in during matchmaking search
                float rCenter = length(float2(pos.x * 0.72, pos.y));
                float searchRipple = 0.5 + 0.5 * sin(rCenter * 5.2 - _SearchPhase);
                float activeWave = lerp(wave, saturate(wave * 0.52 + searchRipple * 0.62), _SearchBlend);

                // Base dark animated Bayer-dithered gradient
                float baseVal = saturate((0.14 + 0.34 * gradDrift + 0.24 * activeWave) * vig);
                half3 col = Dither3(baseVal, _BaseInk0.rgb, _BaseInk1.rgb, _BaseInk2.rgb, bayer, 0.86);

                // Crisp 1px 24x24 pixel diamond crosshatch + crossing nodes + center pips
                float tile = max(round(_TileSize), 4.0);
                float halfTile = floor(tile * 0.5);
                float d1 = PosMod(pix.x + pix.y, tile);
                float d2 = PosMod(pix.x - pix.y, tile);
                bool isLine = (d1 < 0.5) || (d2 < 0.5);
                bool isNode = (d1 < 0.5) && (d2 < 0.5);
                bool isPip = (abs(d1 - halfTile) < 0.5) && (abs(d2 - halfTile) < 0.5);

                // Match-found radial shockwave expanding cleanly from center across the lattice
                float foundRing = 0.0;
                if (_FoundPulse > 0.001 && _FoundPulse < 0.999)
                {
                    float ringR = _FoundPulse * 2.25;
                    float dist = rCenter - ringR;
                    float fade = (1.0 - _FoundPulse) * saturate(_FoundPulse * 6.0);
                    foundRing = exp(-(dist * dist) * 26.0) * fade;
                }

                if (isLine)
                {
                    float hueSel = frac(wave2 + 0.35 * sin(pos.x * 0.8 + th));
                    float tVal = saturate((0.22 + 0.66 * pow(max(activeWave, 0.0001), 1.55)) * vig);
                    half3 threadPrimary = Dither4(tVal, _BaseInk1.rgb, _ThreadDim.rgb, _ThreadMid.rgb, _ThreadHigh.rgb, bayer, 0.76);
                    half3 threadSecondary = Dither4(tVal, _BaseInk1.rgb, _ThreadDim.rgb, _ThreadAlt.rgb, _PipColor.rgb, bayer, 0.76);
                    col = (hueSel < 0.54) ? threadPrimary : threadSecondary;

                    if (isNode && (activeWave * vig) > 0.66)
                        col = _NodeColor.rgb;

                    if (foundRing + bayer * 0.18 > 0.22)
                        col = _FoundColor.rgb;
                }
                else
                {
                    if (isPip && ((activeWave * vig) > 0.56 || foundRing > 0.18))
                        col = (foundRing > 0.18) ? _FoundColor.rgb : _PipColor.rgb;
                    else if (foundRing * 0.55 + bayer * 0.22 > 0.34)
                        col = _ThreadMid.rgb;
                }

                return half4(col, input.color.a);
            }
            ENDHLSL
        }
    }
}
