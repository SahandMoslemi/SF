// Shared by every pass of the Toon shader.
#ifndef SPACEFARM_TOON
#define SPACEFARM_TOON
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"

CBUFFER_START(UnityPerMaterial)
    half4 _Tint, _Shade, _RimColor, _OutlineColor;
    half _Outline, _Sway, _Glow, _FogAmount;
CBUFFER_END

struct Input
{
    float4 positionOS : POSITION;
    float3 normalOS : NORMAL;
    half4 color : COLOR;          // rgb = colour, a = baked corner shading
    float2 uv : TEXCOORD0;        // x = outline on/off, y = glow
    UNITY_VERTEX_INPUT_INSTANCE_ID
};

// Plants and trees lean in the wind, more at the top.
float3 WorldPosition(Input v)
{
    float3 p = TransformObjectToWorld(v.positionOS.xyz);
    float3 root = TransformObjectToWorld(float3(0, 0, 0));
    float lean = max(0, p.y - root.y);
    p.xz += _Sway * lean * float2(sin(_Time.y * 1.7 + root.x * 1.3 + root.z), .6 * sin(_Time.y * 1.3 + root.z * 1.7));
    return p;
}
#endif
