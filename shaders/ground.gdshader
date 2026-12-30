// The ground of a planet. One shader for every style: a theme sets the textures or the plain colours.
shader_type spatial;
render_mode diffuse_burley;

uniform bool painted = false;
uniform sampler2D mask : filter_linear, repeat_disable, hint_default_black;
uniform float world_size = 300.0;
uniform sampler2D grass_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grass_n : hint_roughness_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D path_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D path_n : hint_roughness_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 grass_a : source_color = vec3(0.40, 0.68, 0.25);
uniform vec3 grass_b : source_color = vec3(0.52, 0.78, 0.31);
uniform vec3 path_a : source_color = vec3(0.90, 0.76, 0.52);
uniform vec3 path_b : source_color = vec3(0.80, 0.63, 0.40);
uniform vec3 rock_a : source_color = vec3(0.60, 0.58, 0.62);
uniform vec3 grass_tint : source_color = vec3(1.0);
uniform vec3 dry_tint : source_color = vec3(1.0, 0.92, 0.70);
uniform vec3 path_tint : source_color = vec3(1.0);

varying vec3 wp;
varying vec3 wn;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	wp = VERTEX;
	wn = NORMAL;
	UV = VERTEX.xz;
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 p = wp.xz;
	vec3 m = texture(mask, p / world_size + 0.5).rgb;
	float n1 = noise(p * 0.9);
	float n2 = noise(p * 4.3);
	float big = noise(p * 0.06) * 0.6 + noise(p * 0.19 + 7.0) * 0.4;
	float slope = 1.0 - normalize(wn).y;
	float rock = smoothstep(0.13, 0.24, slope + (n1 - 0.5) * 0.06);
	if (painted) {
		float path = smoothstep(0.47, 0.53, m.r + (n1 - 0.5) * 0.16);
		float edge = smoothstep(0.30, 0.47, m.r + (n1 - 0.5) * 0.16) * (1.0 - path);
		vec3 g = mix(grass_a, grass_b, smoothstep(0.42, 0.58, big));
		g = mix(g, g * 1.10, smoothstep(0.62, 0.66, noise(p * 0.7 + 3.0)));
		vec3 d = mix(path_a, path_b, smoothstep(0.66, 0.70, noise(p * 1.7)));
		vec3 c = mix(g, g * 0.82, edge);
		c = mix(c, d, path);
		c = mix(c, rock_a, rock);
		ALBEDO = c * mix(1.0, 0.72, m.b);
		ROUGHNESS = 0.95;
		SPECULAR = 0.15;
	} else {
		float path = smoothstep(0.35, 0.65, m.r + (n2 - 0.5) * 0.45 + (n1 - 0.5) * 0.2);
		vec2 u1 = p / 3.1, u2 = p.yx / 7.7 + 0.31;
		vec3 g = mix(texture(grass_c, u1).rgb, texture(grass_c, u2).rgb, 0.45);
		g *= grass_tint * mix(vec3(1.0), dry_tint, smoothstep(0.35, 0.8, big)) * mix(0.8, 1.12, noise(p * 0.35));
		vec3 d = mix(texture(path_c, p / 2.6).rgb, texture(path_c, p.yx / 6.1).rgb, 0.35) * path_tint;
		vec3 r = texture(rock_c, p / 3.4).rgb * 0.9;
		vec3 c = mix(mix(g, d, path), r, rock);
		ALBEDO = c * mix(1.0, 0.55, m.b);
		vec3 nn = mix(texture(grass_n, u1).xyz, texture(path_n, p / 2.6).xyz, path);
		NORMAL_MAP = nn;
		NORMAL_MAP_DEPTH = 0.9;
		ROUGHNESS = mix(0.92, 0.85, path);
		SPECULAR = 0.25;
		AO = mix(1.0, 0.6, m.b);
	}
}
