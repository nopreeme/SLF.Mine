#version 330

// Made with MCGUI Maker. In the world this is Minecraft's normal text; on the screen, glyphs with marked corners are
// moved to their place in the player HUD, and Minecraft's own level number (green with a black edge, above the hotbar) is left out.
#if defined(IS_GUI) || defined(IS_SEE_THROUGH)
#define FLAT_TEXT
#endif

#ifndef FLAT_TEXT
#moj_import <minecraft:fog.glsl>
#moj_import <minecraft:sample_lightmap.glsl>
#endif
#moj_import <minecraft:dynamictransforms.glsl>
#moj_import <minecraft:projection.glsl>

in vec3 Position;
in vec4 Color;
in vec2 UV0;

#ifndef FLAT_TEXT
in ivec2 UV2;
uniform sampler2D Sampler2;
out float sphericalVertexDistance;
out float cylindricalVertexDistance;
#endif

#ifdef IS_GUI
uniform sampler2D Sampler0;
flat out int hudGlyph;
#endif

out vec4 vertexColor;
out vec2 texCoord0;

void main() {
    texCoord0 = UV0;
    vertexColor = Color;
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);

#ifndef FLAT_TEXT
    sphericalVertexDistance = fog_spherical_distance(Position);
    cylindricalVertexDistance = fog_cylindrical_distance(Position);
    vertexColor *= sample_lightmap(Sampler2, UV2);
#endif

#ifdef IS_GUI
    hudGlyph = 0;
    ivec4 mark = ivec4(round(texelFetch(Sampler0, ivec2(floor(UV0 * vec2(textureSize(Sampler0, 0)))), 0) * 255.0));
    vec2 gui = vec2(2.0 / ProjMat[0][0], abs(2.0 / ProjMat[1][1]));
    float middle = floor(ceil(gui.x - 0.01) / 2.0);
    if (mark.a == 3 && (mark.r == 73 || mark.r == 74)) {
        hudGlyph = 1;
        float size = min(gui.y / 1080.0, gui.x / 1500.0) * 1.00;
        float x = (Position.x - middle + float(mark.b - 128)) * size + (mark.r == 74 ? gui.x : 0.0);
        float y = gui.y - float(mark.g) * size;
        gl_Position = ProjMat * ModelViewMat * vec4(x, y, Position.z, 1.0);
        vertexColor = vec4(1.0, 1.0, 1.0, Color.a);
    } else if (abs(Position.x - middle) < 24.0 && Position.y > gui.y - 38.0 && Position.y < gui.y - 22.0
               && (distance(Color.rgb, vec3(128.0, 255.0, 32.0) / 255.0) < 0.01 || Color.rgb == vec3(0.0))) {
        gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
    }
#endif
}
