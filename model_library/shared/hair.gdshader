// Hair made of strips: soft edges without sorting, little shine, and light that wraps so no strip flashes white.
shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, diffuse_lambert_wrap, alpha_to_coverage;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 tint = vec3(1.0);
// another hair colour: the light and dark of the strands stay, the colour is new
uniform vec4 dye : source_color = vec4(1.0, 1.0, 1.0, 0.0);
uniform float cutoff : hint_range(0.0, 1.0) = 0.42;
uniform float roughness : hint_range(0.0, 1.0) = 0.72;

void fragment() {
	vec4 c = texture(albedo_tex, UV);
	// thin strands keep their width far away
	vec2 d = vec2(textureSize(albedo_tex, 0));
	float lod = max(0.0, 0.5 * log2(max(dot(dFdx(UV) * d, dFdx(UV) * d), dot(dFdy(UV) * d, dFdy(UV) * d))));
	ALPHA = clamp(c.a * (1.0 + lod * 0.25), 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = cutoff;
	ALPHA_ANTIALIASING_EDGE = cutoff * 0.6;
	ALPHA_TEXTURE_COORDINATE = UV * d;
	ALBEDO = c.rgb * tint;
	if (dye.a > 0.0) {
		vec3 w = vec3(0.3, 0.6, 0.1);
		float usual = max(dot(textureLod(albedo_tex, vec2(0.5), 12.0).rgb, w), 0.004);
		ALBEDO = mix(ALBEDO, dye.rgb * clamp(pow(dot(c.rgb, w) / usual, 0.6), 0.4, 1.7), dye.a);
	}
	ROUGHNESS = roughness;
	SPECULAR = FRONT_FACING ? 0.22 : 0.0;
	AO = FRONT_FACING ? 1.0 : 0.45;
}
