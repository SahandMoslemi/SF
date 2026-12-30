// Pictures in the world: particles and speech bubbles.
Shader "SpaceFarm/Sprite"
{
    Properties { _MainTex ("Picture", 2D) = "white" {} [Enum(On,4,Always,8)] _Depth ("Depth test", Float) = 4 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" }
        Blend SrcAlpha OneMinusSrcAlpha
        ZWrite Off Cull Off ZTest [_Depth]
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
            CBUFFER_START(UnityPerMaterial)
                float4 _MainTex_ST; float _Depth;
            CBUFFER_END
            struct A { float4 p : POSITION; half4 c : COLOR; float2 uv : TEXCOORD0; };
            struct V2F { float4 p : SV_POSITION; half4 c : COLOR; float2 uv : TEXCOORD0; };
            V2F vert(A a) { V2F o; o.p = TransformObjectToHClip(a.p.xyz); o.c = a.c; o.uv = a.uv; return o; }
            half4 frag(V2F i) : SV_Target { return SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv) * i.c; }
            ENDHLSL
        }
    }
}
