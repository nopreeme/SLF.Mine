#version 330

// Made with MCGUI Maker: Minecraft's normal text, but the letters of the Player HUD are smoothed when they are scaled.
#if defined(IS_GUI) || defined(IS_SEE_THROUGH)
#define FLAT_TEXT
#endif

#ifndef FLAT_TEXT
#moj_import <minecraft:fog.glsl>
#endif
#moj_import <minecraft:dynamictransforms.glsl>

uniform sampler2D Sampler0;

#ifndef FLAT_TEXT
in float sphericalVertexDistance;
in float cylindricalVertexDistance;
#endif

in vec4 vertexColor;
in vec2 texCoord0;

out vec4 fragColor;

#ifdef IS_GUI
flat in int hudGlyph;

vec4 between(vec2 uv) {
    vec2 at = uv * vec2(textureSize(Sampler0, 0)) - 0.5;
    ivec2 i = ivec2(floor(at));
    vec2 k = at - floor(at);
    vec4 a = texelFetch(Sampler0, i, 0), b = texelFetch(Sampler0, i + ivec2(1, 0), 0);
    vec4 c = texelFetch(Sampler0, i + ivec2(0, 1), 0), d = texelFetch(Sampler0, i + ivec2(1, 1), 0);
    a.rgb *= a.a; b.rgb *= b.a; c.rgb *= c.a; d.rgb *= d.a;
    return mix(mix(a, b, k.x), mix(c, d, k.x), k.y);
}

vec4 hudColor() {
    vec2 dx = dFdx(texCoord0) * 0.25, dy = dFdy(texCoord0) * 0.25;
    vec4 c = 4.0 * length(dx * vec2(textureSize(Sampler0, 0))) < 1.3 ? between(texCoord0)
        : 0.25 * (between(texCoord0 + dx + dy) + between(texCoord0 - dx + dy) + between(texCoord0 + dx - dy)
                  + between(texCoord0 - dx - dy));
    return c.a > 0.0 ? vec4(c.rgb / c.a, c.a) : vec4(0.0);
}
#endif

void main() {
    vec4 color = texture(Sampler0, texCoord0);
#ifdef IS_GRAYSCALE
    color = color.rrrr;
#endif
#ifdef IS_GUI
    if (hudGlyph == 1) {
        color = hudColor();
    }
#endif
    color *= vertexColor;
#ifndef IS_SEE_THROUGH
    color *= ColorModulator;
#endif
    if (color.a < 0.1) {
        discard;
    }
#ifdef IS_SEE_THROUGH
    color *= ColorModulator;
#endif
#ifndef FLAT_TEXT
    color = apply_fog(color, sphericalVertexDistance, cylindricalVertexDistance, FogEnvironmentalStart,
                      FogEnvironmentalEnd, FogRenderDistanceStart, FogRenderDistanceEnd, FogColor);
#endif
    fragColor = color;
}
