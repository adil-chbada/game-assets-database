// Water without a picture: two sets of small waves, darker straight down, lighter far away.
shader_type spatial;
render_mode specular_schlick_ggx;

uniform vec3 deep : source_color = vec3(0.02, 0.09, 0.11);
uniform vec3 light : source_color = vec3(0.16, 0.34, 0.36);
uniform float speed = 0.35;
uniform float size = 0.55;
uniform float rough : hint_range(0.0, 1.0) = 0.08;

varying vec3 world;

vec2 wave(vec2 p, float t) {
	vec2 g = vec2(0.0);
	float a = 1.0;
	float f = size;
	for (int i = 0; i < 5; i++) {
		float r = float(i) * 2.17 + 0.6;
		vec2 d = vec2(cos(r), sin(r));
		g += d * cos(dot(p, d) * f + t * (1.0 + 0.35 * float(i))) * a;
		f *= 1.83;
		a *= 0.72;
	}
	return g;
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 g = wave(world.xz, TIME * speed * 3.0) * 0.045;
	vec3 n = normalize(vec3(-g.x, 1.0, -g.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	ALBEDO = mix(deep, light, f);
	ROUGHNESS = rough;
	SPECULAR = 0.6;
}
