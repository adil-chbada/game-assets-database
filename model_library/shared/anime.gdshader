// Drawn look: light has one clear edge, shade keeps its colour, and the picture itself does the rest.
shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, specular_disabled;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float cutoff : hint_range(0.0, 1.0) = 0.0;
uniform vec3 shade : source_color = vec3(0.86, 0.72, 0.80);
uniform float edge : hint_range(0.001, 0.5) = 0.06;
uniform float rim : hint_range(0.0, 1.0) = 0.25;
uniform vec3 tint = vec3(1.0);
// another hair colour, only where the small picture is white
uniform sampler2D hair_mask : filter_linear, repeat_disable, hint_default_black;
uniform float hair_level = 0.2;
uniform vec4 dye : source_color = vec4(1.0, 1.0, 1.0, 0.0);

void fragment() {
	vec4 c = texture(albedo_tex, UV);
	if (cutoff > 0.0) {
		if (c.a < cutoff) discard;
	}
	if (dye.a > 0.0) {
		c.rgb = mix(c.rgb, dye.rgb * clamp(pow(dot(c.rgb, vec3(0.3, 0.6, 0.1)) / max(hair_level, 0.004), 0.6), 0.4, 1.7), dye.a * texture(hair_mask, UV).r);
	}
	ALBEDO = c.rgb * tint;
	ROUGHNESS = 1.0;
	float r = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	EMISSION = c.rgb * smoothstep(0.35, 0.55, r) * rim * 0.35;
}

void light() {
	float d = dot(NORMAL, LIGHT);
	float lit = smoothstep(-edge, edge, d + 0.05) * smoothstep(0.25, 0.65, ATTENUATION);
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : ATTENUATION;
	DIFFUSE_LIGHT += mix(shade * 0.62, vec3(1.0), lit) * LIGHT_COLOR / PI * 0.9 * reach;
}
