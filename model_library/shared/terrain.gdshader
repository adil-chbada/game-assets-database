// Natural ground: grass or sand, a path through it, and rock where it is steep.
// The mesh says where: colour R = path, G = rock, B = shade. UVs are metres.
shader_type spatial;
render_mode diffuse_burley;

uniform sampler2D ground_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ground_n : hint_roughness_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D path_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D path_n : hint_roughness_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 ground_tint : source_color = vec3(1.0);
uniform vec3 other_tint : source_color = vec3(1.0, 0.95, 0.82);
uniform vec3 path_tint : source_color = vec3(1.0);
uniform vec3 rock_tint : source_color = vec3(0.9);
uniform float ground_size = 3.1;
uniform float path_size = 2.6;
uniform float rock_size = 4.0;
uniform float wet = 0.0;

varying vec3 at;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = UV;
	float n1 = noise(p * 0.9);
	float n2 = noise(p * 4.3);
	float big = noise(p * 0.06) * 0.6 + noise(p * 0.19 + 7.0) * 0.4;
	float path = smoothstep(0.35, 0.65, COLOR.r + (n2 - 0.5) * 0.4 + (n1 - 0.5) * 0.25);
	float rock = smoothstep(0.35, 0.65, COLOR.g + (n1 - 0.5) * 0.3);
	vec2 u1 = p / ground_size, u2 = p.yx / (ground_size * 2.45) + 0.31;
	vec3 g = mix(texture(ground_c, u1).rgb, texture(ground_c, u2).rgb, 0.4);
	g *= mix(ground_tint, other_tint, smoothstep(0.35, 0.8, big)) * mix(0.82, 1.1, noise(p * 0.35));
	vec3 d = mix(texture(path_c, p / path_size).rgb, texture(path_c, p.yx / (path_size * 2.3)).rgb, 0.35) * path_tint;
	vec3 r = texture(rock_c, vec2(p.x + p.y, at.y * 1.3) / rock_size).rgb * rock_tint;
	ALBEDO = mix(mix(g, d, path), r, rock) * mix(1.0, 0.55, COLOR.b);
	NORMAL_MAP = mix(texture(ground_n, u1).xyz, texture(path_n, p / path_size).xyz, path);
	NORMAL_MAP_DEPTH = 0.9;
	ROUGHNESS = mix(mix(0.92, 0.85, path), 0.35, wet * COLOR.b);
	SPECULAR = 0.25;
	AO = mix(1.0, 0.65, COLOR.b);
}
