// The ground for phones: the same look as ground.gdshader with far fewer sums for each dot. The noise is a small picture.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled;

uniform bool painted = false;
uniform sampler2D mask : filter_linear, repeat_disable, hint_default_black;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float world_size = 300.0;
uniform sampler2D grass_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D path_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 grass_a : source_color = vec3(0.40, 0.68, 0.25);
uniform vec3 grass_b : source_color = vec3(0.52, 0.78, 0.31);
uniform vec3 path_a : source_color = vec3(0.90, 0.76, 0.52);
uniform vec3 path_b : source_color = vec3(0.80, 0.63, 0.40);
uniform vec3 rock_a : source_color = vec3(0.60, 0.58, 0.62);
uniform vec3 grass_tint : source_color = vec3(1.0);
uniform vec3 dry_tint : source_color = vec3(1.0, 0.92, 0.70);
uniform vec3 path_tint : source_color = vec3(1.0);

varying highp vec2 at;
varying float slope;

void vertex() {
	at = VERTEX.xz;
	slope = 1.0 - NORMAL.y;
}

void fragment() {
	vec3 m = texture(mask, at / world_size + 0.5).rgb;
	float n1 = texture(noise_tex, at * 0.0140625).r;
	float big = texture(noise_tex, at * 0.0016).r;
	float rock = smoothstep(0.13, 0.24, slope + (n1 - 0.5) * 0.06);
	vec3 c;
	if (painted) {
		float w = m.r + (n1 - 0.5) * 0.16;
		float path = smoothstep(0.47, 0.53, w);
		float edge = smoothstep(0.30, 0.47, w) * (1.0 - path);
		vec3 g = mix(grass_a, grass_b, smoothstep(0.42, 0.58, big)) * mix(1.0, 0.82, edge);
		c = mix(mix(g, mix(path_a, path_b, smoothstep(0.66, 0.70, n1)), path), rock_a, rock) * mix(1.0, 0.72, m.b);
	} else {
		float path = smoothstep(0.35, 0.65, m.r + (n1 - 0.5) * 0.5);
		vec3 g = texture(grass_c, at / 3.1).rgb * grass_tint * mix(vec3(1.0), dry_tint, smoothstep(0.35, 0.8, big)) * mix(0.8, 1.12, n1);
		c = mix(g, texture(path_c, at / 2.6).rgb * path_tint, path);
		c = mix(c, texture(rock_c, at / 3.4).rgb * 0.9, rock) * mix(1.0, 0.55, m.b);
	}
	ALBEDO = c;
	ROUGHNESS = 1.0;
}
