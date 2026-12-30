// Car paint that takes any colour. The picture says where dust lies (red), where rust ate it (green) and small changes of shade (blue).
shader_type spatial;

uniform vec4 paint : source_color = vec4(0.6, 0.1, 0.08, 1.0);
uniform sampler2D mask_tex : filter_linear_mipmap_anisotropic;
uniform vec4 dust : source_color = vec4(0.522, 0.475, 0.41, 1.0);
uniform vec4 rust : source_color = vec4(0.5, 0.31, 0.185, 1.0);
uniform vec4 rust_deep : source_color = vec4(0.25, 0.125, 0.085, 1.0);
/// 1 as painted, 0 straight from the wash
uniform float dirt : hint_range(0.0, 1.5) = 1.0;

void fragment() {
	vec3 m = texture(mask_tex, UV).rgb;
	float d = clamp(m.r * dirt, 0.0, 1.0);
	vec3 c = paint.rgb * (0.94 + 0.12 * m.b);
	c = mix(c, dust.rgb, d);
	c = mix(c, mix(rust_deep.rgb, rust.rgb, m.b), m.g);
	ALBEDO = c;
	ROUGHNESS = clamp(0.28 + 0.75 * d + 0.55 * m.g, 0.0, 1.0);
	SPECULAR = 0.5 * (1.0 - 0.6 * m.g);
	CLEARCOAT = 0.6 * (1.0 - clamp(d * 2.0 + m.g, 0.0, 1.0));
	CLEARCOAT_ROUGHNESS = 0.12;
}
