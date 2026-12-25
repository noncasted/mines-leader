Shader "Game/UI/GameplayDuelLattice"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1, 1, 1, 1)

        _LeftBase0 ("Left Base 0 (Ink 0)", Color) = (0.03529412, 0.03921569, 0.07843138, 1)
        _LeftBase1 ("Left Base 1 (Red 0)", Color) = (0.14117648, 0.08235294, 0.15294118, 1)
        _LeftBase2 ("Left Base 2 (Red 1)", Color) = (0.25490198, 0.11372549, 0.19215687, 1)
        _LeftLine1 ("Left Line 1 (Red 1)", Color) = (0.25490198, 0.11372549, 0.19215687, 1)
        _LeftLine2 ("Left Line 2 (Red 2)", Color) = (0.45882353, 0.14117648, 0.21960784, 1)
        _LeftLine3 ("Left Line 3 (Wood 1)", Color) = (0.47843137, 0.28235295, 0.25490198, 1)
        _LeftPip ("Left Center Pip (Red 2)", Color) = (0.45882353, 0.14117648, 0.21960784, 1)

        _RightBase0 ("Right Base 0 (Ink 0)", Color) = (0.03529412, 0.03921569, 0.07843138, 1)
        _RightBase1 ("Right Base 1 (Green 0)", Color) = (0.09803922, 0.20000000, 0.17647060, 1)
        _RightBase2 ("Right Base 2 (Green 1)", Color) = (0.14509805, 0.33725490, 0.18039216, 1)
        _RightLine1 ("Right Line 1 (Green 0)", Color) = (0.09803922, 0.20000000, 0.17647060, 1)
        _RightLine2 ("Right Line 2 (Green 1)", Color) = (0.14509805, 0.33725490, 0.18039216, 1)
        _RightLine3 ("Right Line 3 (Green 2)", Color) = (0.27450982, 0.50980395, 0.19607843, 1)
        _RightPip ("Right Center Pip (Green 2)", Color) = (0.27450982, 0.50980395, 0.19607843, 1)

        _DamageColor ("HP Loss Flash Color", Color) = (0.81176470, 0.34117648, 0.23529412, 1)
        _DamageDimColor ("HP Loss Deep Color", Color) = (0.64705884, 0.18823530, 0.18823530, 1)

        _GridHeight ("Native Pixel Height", Float) = 288
        _TileSize ("Diamond Tile Size (px)", Float) = 24
        _Speed ("Wave Speed", Float) = 1.0472
        _UseExternalPhase ("Use External Phase", Float) = 0
        _LeftPhase ("Left Wave Phase", Float) = 0
        _RightPhase ("Right Wave Phase", Float) = 0
        _LeftIntensity ("Left Turn Intensity", Range(0.2, 1.3)) = 1
        _RightIntensity ("Right Turn Intensity", Range(0.2, 1.3)) = 1
        _LeftDamagePulse ("Left HP Damage Pulse", Range(0, 1)) = 0
        _RightDamagePulse ("Right HP Damage Pulse", Range(0, 1)) = 0

        _Explosion0 ("Explosion Slot 0 (uv.x, uv.y, progress, radius)", Vector) = (0, 0, 0, 0)
        _Explosion1 ("Explosion Slot 1 (uv.x, uv.y, progress, radius)", Vector) = (0, 0, 0, 0)
        _Explosion2 ("Explosion Slot 2 (uv.x, uv.y, progress, radius)", Vector) = (0, 0, 0, 0)
        _Explosion3 ("Explosion Slot 3 (uv.x, uv.y, progress, radius)", Vector) = (0, 0, 0, 0)
        _ExplosionColor0 ("Explosion Color 0", Color) = (0.81176470, 0.34117648, 0.23529412, 1)
        _ExplosionColor1 ("Explosion Color 1", Color) = (0.81176470, 0.34117648, 0.23529412, 1)
        _ExplosionColor2 ("Explosion Color 2", Color) = (0.81176470, 0.34117648, 0.23529412, 1)
        _ExplosionColor3 ("Explosion Color 3", Color) = (0.81176470, 0.34117648, 0.23529412, 1)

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
                half4 _LeftBase0;
                half4 _LeftBase1;
                half4 _LeftBase2;
                half4 _LeftLine1;
                half4 _LeftLine2;
                half4 _LeftLine3;
                half4 _LeftPip;
                half4 _RightBase0;
                half4 _RightBase1;
                half4 _RightBase2;
                half4 _RightLine1;
                half4 _RightLine2;
                half4 _RightLine3;
                half4 _RightPip;
                half4 _DamageColor;
                half4 _DamageDimColor;
                float _GridHeight;
                float _TileSize;
                float _Speed;
                float _UseExternalPhase;
                float _LeftPhase;
                float _RightPhase;
                float _LeftIntensity;
                float _RightIntensity;
                float _LeftDamagePulse;
                float _RightDamagePulse;
                float4 _Explosion0;
                float4 _Explosion1;
                float4 _Explosion2;
                float4 _Explosion3;
                half4 _ExplosionColor0;
                half4 _ExplosionColor1;
                half4 _ExplosionColor2;
                half4 _ExplosionColor3;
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

            float EvalExplosionRing(float2 uv, float aspect, float4 slot)
            {
                float p = slot.z;
                if (p <= 0.001 || p >= 0.999)
                    return 0.0;

                float2 delta = (uv - slot.xy) * float2(aspect, 1.0);
                float dist = length(delta);
                float ringR = p * max(slot.w, 0.25);
                float dr = dist - ringR;
                float fade = (1.0 - p) * saturate(p * 8.0);
                float ring = exp(-(dr * dr) * 95.0);
                float core = exp(-(dist * dist) * 18.0) * saturate(1.0 - p * 2.6) * 0.65;
                return saturate(ring + core) * fade;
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
                #if UNITY_UV_STARTS_AT_TOP
                screenUV.y = 1.0 - screenUV.y;
                #endif
                float2 pix = floor(screenUV * float2(gridW, gridH));
                float2 uv = (pix + 0.5) / float2(gridW, gridH);
                float2 pos = float2((uv.x * 2.0 - 1.0) * aspect, uv.y * 2.0 - 1.0);

                float bayer = Bayer4(pix);
                float thL = (_UseExternalPhase > 0.5) ? _LeftPhase : (_Time.y * _Speed);
                float thR = (_UseExternalPhase > 0.5) ? _RightPhase : (_Time.y * _Speed);

                float side = 1.0 / (1.0 + exp(-pos.x * 6.0));
                bool useRight = (side + bayer * 0.38) > 0.5;

                // Slow opposing waves rippling gently from outer flanks toward the center duel line
                float waveL = 0.5 + 0.5 * sin((-pos.x * 2.2 + pos.y * 0.8) - thL + 0.4 * sin(pos.y * 2.5));
                float waveR = 0.5 + 0.5 * sin((pos.x * 2.2 + pos.y * 0.8) - thR + 0.4 * cos(pos.y * 2.5));

                float intensityL = saturate(_LeftIntensity);
                float intensityR = saturate(_RightIntensity);

                // Clear faction tint modulated by active-turn intensity (inactive half gently dimmed)
                float sideStrength = saturate(abs(pos.x) * 0.72 + 0.28);
                half3 baseL = Dither3((0.26 + 0.38 * waveL) * sideStrength * intensityL, _LeftBase0.rgb, _LeftBase1.rgb, _LeftBase2.rgb, bayer, 0.85);
                half3 baseR = Dither3((0.26 + 0.38 * waveR) * sideStrength * intensityR, _RightBase0.rgb, _RightBase1.rgb, _RightBase2.rgb, bayer, 0.85);
                half3 col = useRight ? baseR : baseL;

                // HP loss ripple & flash strictly on the damaged player's half
                float dmgPulse = useRight ? _RightDamagePulse : _LeftDamagePulse;
                float dmgEnv = 0.0;
                if (dmgPulse > 0.001 && dmgPulse < 0.999)
                {
                    float sweep = exp(-pow(abs(pos.y) - dmgPulse * 1.35, 2.0) * 7.0);
                    float env = sin(dmgPulse * 3.14159265) * (1.0 - dmgPulse * 0.35);
                    dmgEnv = saturate((0.45 + 0.65 * sweep) * env);
                }

                // Evaluate up to 4 concurrent radial explosion shockwaves
                float ex0 = EvalExplosionRing(uv, aspect, _Explosion0);
                float ex1 = EvalExplosionRing(uv, aspect, _Explosion1);
                float ex2 = EvalExplosionRing(uv, aspect, _Explosion2);
                float ex3 = EvalExplosionRing(uv, aspect, _Explosion3);

                float exMax = ex0;
                half3 exCol = _ExplosionColor0.rgb;
                if (ex1 > exMax) { exMax = ex1; exCol = _ExplosionColor1.rgb; }
                if (ex2 > exMax) { exMax = ex2; exCol = _ExplosionColor2.rgb; }
                if (ex3 > exMax) { exMax = ex3; exCol = _ExplosionColor3.rgb; }

                float tile = max(round(_TileSize), 4.0);
                float halfTile = floor(tile * 0.5);
                float d1 = PosMod(pix.x + pix.y, tile);
                float d2 = PosMod(pix.x - pix.y, tile);
                bool isLine = (d1 < 0.5) || (d2 < 0.5);
                bool isPip = (abs(d1 - halfTile) < 0.5) && (abs(d2 - halfTile) < 0.5);

                if (isLine)
                {
                    if (useRight)
                    {
                        float tR = saturate((0.28 + 0.68 * pow(max(waveR, 0.0001), 1.4)) * intensityR);
                        col = Dither4(tR, _RightBase0.rgb, _RightLine1.rgb, _RightLine2.rgb, _RightLine3.rgb, bayer, 0.80);
                    }
                    else
                    {
                        float tL = saturate((0.28 + 0.68 * pow(max(waveL, 0.0001), 1.4)) * intensityL);
                        col = Dither4(tL, _LeftBase0.rgb, _LeftLine1.rgb, _LeftLine2.rgb, _LeftLine3.rgb, bayer, 0.80);
                    }

                    if (dmgEnv + bayer * 0.22 > 0.36)
                        col = (dmgEnv + bayer * 0.18 > 0.64) ? _DamageColor.rgb : _DamageDimColor.rgb;

                    if (exMax + bayer * 0.18 > 0.22)
                        col = exCol;
                }
                else
                {
                    if (dmgEnv * 0.65 + bayer * 0.25 > 0.42)
                        col = _DamageDimColor.rgb;

                    if (exMax * 0.60 + bayer * 0.24 > 0.34)
                        col = exCol;

                    if (isPip)
                    {
                        if (exMax > 0.18)
                            col = exCol;
                        else if (dmgEnv > 0.32)
                            col = _DamageColor.rgb;
                        else if (useRight && waveR * intensityR > 0.58)
                            col = _RightPip.rgb;
                        else if (!useRight && waveL * intensityL > 0.58)
                            col = _LeftPip.rgb;
                    }
                }

                return half4(col, input.color.a);
            }
            ENDHLSL
        }
    }
}
