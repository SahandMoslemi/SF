Shader "SpaceFarm/Sky"
{
    Properties
    {
        _Top ("Top", Color) = (.37,.34,.66,1)
        _Middle ("Middle", Color) = (.62,.54,.84,1)
        _Bottom ("Bottom", Color) = (.95,.80,.88,1)
    }
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Top, _Middle, _Bottom;
            CBUFFER_END
            struct V2F { float4 positionCS : SV_POSITION; float3 dir : TEXCOORD0; float4 screen : TEXCOORD1; };

            V2F vert(float4 p : POSITION)
            {
                V2F o;
                o.positionCS = TransformObjectToHClip(p.xyz);
                o.dir = p.xyz;
                o.screen = ComputeScreenPos(o.positionCS);
                return o;
            }

            float hash(float2 p) { p = frac(p * float2(123.34, 456.21)); p += dot(p, p + 45.32); return frac(p.x * p.y); }

            half4 frag(V2F i) : SV_Target
            {
                float2 uv = i.screen.xy / i.screen.w;
                half3 c = lerp(_Bottom.rgb, _Middle.rgb, smoothstep(-.05, .50, uv.y));
                c = lerp(c, _Top.rgb, smoothstep(.45, 1.05, uv.y));
                float3 d = normalize(i.dir);
                float2 g = float2(atan2(d.x, d.z), asin(d.y)) * 26;
                float2 cell = floor(g), f = frac(g) - .5;
                float r = hash(cell);
                float2 off = (float2(hash(cell + 3), hash(cell + 7)) - .5) * .7;
                float twinkle = .65 + .35 * sin(_Time.y * (1 + r * 2) + r * 40);
                float star = smoothstep(.055 * r + .012, 0, length(f - off)) * step(.62, r) * twinkle;
                c += star * smoothstep(.25, .7, uv.y) * half3(1, .97, .9) * .8;
                return half4(c, 1);
            }
            ENDHLSL
        }
    }
}
