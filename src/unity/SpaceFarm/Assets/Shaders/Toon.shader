Shader "SpaceFarm/Toon"
{
    Properties
    {
        _Tint ("Tint", Color) = (1,1,1,1)
        _Shade ("Shadow colour", Color) = (.66,.60,.84,1)
        _RimColor ("Rim light", Color) = (.80,.78,1,.30)
        _OutlineColor ("Outline colour", Color) = (.50,.34,.31,1)
        _Outline ("Outline width in metres", Float) = .012
        _Sway ("Wind", Float) = 0
        _Glow ("Glow strength", Float) = 1
        _FogAmount ("Fog", Range(0,1)) = 1
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }

        Pass
        {
            Name "Toon"
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile_fog
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #include "ToonCore.hlsl"

            struct V2F
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                half3 normalWS : TEXCOORD1;
                half4 color : TEXCOORD2;
                half2 glowFog : TEXCOORD3;
            };

            V2F vert(Input v)
            {
                UNITY_SETUP_INSTANCE_ID(v);
                V2F o;
                o.positionWS = WorldPosition(v);
                o.positionCS = TransformWorldToHClip(o.positionWS);
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                o.color = half4(SRGBToLinear(v.color.rgb), v.color.a);
                o.glowFog = half2(v.uv.y * _Glow, ComputeFogFactor(o.positionCS.z));
                return o;
            }

            half4 frag(V2F i) : SV_Target
            {
                half3 n = normalize(i.normalWS);
                half3 view = GetWorldSpaceNormalizeViewDir(i.positionWS);
                Light sun = GetMainLight(TransformWorldToShadowCoord(i.positionWS));
                half facing = dot(n, sun.direction) * .5 + .5;
                half lit = smoothstep(.32, .66, facing) * lerp(.0, 1, sun.shadowAttenuation);
                half3 albedo = i.color.rgb * _Tint.rgb;
                half corner = lerp(.35, 1, i.color.a);
                half3 light = lerp(_Shade.rgb, sun.color, lit) * lerp(half3(corner, corner, corner), half3(1,1,1), corner * .4);
                half3 c = albedo * light;
                half rim = pow(1 - saturate(dot(n, view)), 3) * saturate(n.y * .5 + .6);
                c += _RimColor.rgb * rim * _RimColor.a * (albedo + .25);
                c = lerp(c, albedo, saturate(i.glowFog.x * .8)) + albedo * max(0, i.glowFog.x - .3) * .32;
                c = lerp(c, MixFog(c, i.glowFog.y), _FogAmount);
                return half4(c, 1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "Outline"
            Tags { "LightMode"="SRPDefaultUnlit" }
            Cull Front
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile_fog
            #include "ToonCore.hlsl"

            struct V2F { float4 positionCS : SV_POSITION; half3 color : TEXCOORD0; half fog : TEXCOORD1; };

            V2F vert(Input v)
            {
                UNITY_SETUP_INSTANCE_ID(v);
                V2F o;
                float3 p = WorldPosition(v) + normalize(TransformObjectToWorldNormal(v.normalOS)) * _Outline * v.uv.x;
                o.positionCS = TransformWorldToHClip(p);
                if (v.uv.x < .5) o.positionCS = float4(2, 2, 2, 1);       // no outline here: move it off screen
                o.color = lerp(_OutlineColor.rgb, SRGBToLinear(v.color.rgb) * _OutlineColor.rgb, .55);
                o.fog = ComputeFogFactor(o.positionCS.z);
                return o;
            }

            half4 frag(V2F i) : SV_Target
            {
                return half4(lerp(i.color, MixFog(i.color, i.fog), _FogAmount), 1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode"="ShadowCaster" }
            ColorMask 0
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "ToonCore.hlsl"
            float3 _LightDirection;

            float4 vert(Input v) : SV_POSITION
            {
                UNITY_SETUP_INSTANCE_ID(v);
                float3 n = TransformObjectToWorldNormal(v.normalOS);
                return ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(WorldPosition(v), n, _LightDirection)));
            }
            half4 frag() : SV_Target { return 0; }
            ENDHLSL
        }
    }
}
