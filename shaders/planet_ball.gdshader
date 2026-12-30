// A planet seen from space, painted in the colours of its theme.
shader_type spatial;
render_mode specular_schlick_ggx, fog_disabled, shadows_disabled;
uniform vec3 land_a : source_color = vec3(0.35, 0.60, 0.25);
uniform vec3 land_b : source_color = vec3(0.70, 0.62, 0.40);
uniform vec3 sea : source_color = vec3(0.10, 0.32, 0.55);
uniform vec3 air : source_color = vec3(0.55, 0.80, 1.0);
uniform vec3 cloud : source_color = vec3(1.0);
uniform float hard = 0.0;
uniform float scale = 2.4;
uniform float seed = 0.0;
uniform float grey = 0.0;
varying vec3 q;

float hash(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float noise(vec3 p) {
	vec3 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z);
}
float fbm(vec3 p) { return noise(p) * 0.5 + noise(p * 2.03) * 0.25 + noise(p * 4.1) * 0.15 + noise(p * 8.3) * 0.10; }

void vertex() { q = normalize(VERTEX); }

void fragment() {
	vec3 p = q * scale + seed;
	float h = fbm(p);
	float w = mix(0.05, 0.004, hard);
	float land = smoothstep(0.5 - w, 0.5 + w, h);
	vec3 l = mix(land_a, land_b, smoothstep(0.56 - w, 0.62 + w, h));
	vec3 c = mix(sea * mix(0.75, 1.15, smoothstep(0.3, 0.5, h)), l, land);
	float cl = fbm(p * 1.4 + vec3(TIME * 0.02, 11.0, 0.0));
	c = mix(c, cloud, smoothstep(0.55 - w, 0.62 + w, cl) * 0.85);
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5);
	c = mix(c, vec3(dot(c, vec3(0.33))) * 0.55, grey);
	ALBEDO = c;
	EMISSION = air * rim * mix(0.75, 0.2, grey);
	ROUGHNESS = mix(0.45, 0.95, max(land, hard));
}
