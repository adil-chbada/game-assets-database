// A drawn wall, roof, road or window: one colour, a pattern worked out from the metres, light with one clear edge. No picture.
shader_type spatial;
render_mode cull_disabled, specular_disabled;

uniform vec3 color : source_color = vec3(1.0);
uniform vec3 line : source_color = vec3(0.6);
// 0 plain, 1 blocks, 2 roof tiles, 3 boards, 4 stripes, 5 window, 6 blotches, 7 squares
uniform int pattern = 0;
uniform vec2 size = vec2(0.4, 0.2);
uniform float glow = 0.0;
uniform vec3 shade : source_color = vec3(0.78, 0.74, 0.90);
varying float up;

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float soft(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float thin(float d, float w) { float a = fwidth(d) + 0.0005; return (1.0 - smoothstep(w, w + a, d)) * clamp(w * 2.0 / a, 0.0, 1.0); }

void vertex() { up = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y; }

void fragment() {
	vec3 c = color;
	vec2 q = UV / size;
	if (pattern == 1) {
		q.x += 0.5 * mod(floor(q.y), 2.0);
		vec2 d = (0.5 - abs(fract(q) - 0.5)) * size;
		c = mix(c, line, max(thin(d.x, 0.006), thin(d.y, 0.006)));
		c *= 0.96 + 0.07 * hash(floor(q));
	} else if (pattern == 2) {
		float x = fract(q.x), y = fract(q.y);
		float edge_ = 0.10 * sin(x * 3.14159);
		c = mix(line, c, smoothstep(0.0, 0.35, y - edge_ + 0.12));
		c *= 0.90 + 0.14 * sin(x * 3.14159);
	} else if (pattern == 3) {
		c = mix(c, line, thin((0.5 - abs(fract(q.x) - 0.5)) * size.x, 0.006));
		c *= 0.95 + 0.08 * hash(vec2(floor(q.x), 3.0));
	} else if (pattern == 4) {
		c = mix(c, line, step(0.5, fract(q.x)));
	} else if (pattern == 5) {
		float s = fract((UV.x + UV.y * 0.6) / size.x);
		c = mix(line, c, clamp(fract(UV.y / size.y), 0.0, 1.0));
		c = mix(c, vec3(1.0), 0.45 * (step(0.30, s) - step(0.42, s) + step(0.47, s) - step(0.50, s)));
	} else if (pattern == 6) {
		float n = soft(UV / size) * 0.65 + soft(UV / size * 2.7) * 0.35;
		c = mix(c, line, smoothstep(0.48, 0.54, n));
	} else if (pattern == 7) {
		vec2 d = (0.5 - abs(fract(q) - 0.5)) * size;
		c = mix(c, line, max(thin(d.x, 0.008), thin(d.y, 0.008)));
	}
	ALBEDO = c;
	ROUGHNESS = 1.0;
	EMISSION = c * glow;
}

void light() {
	float d = dot(NORMAL, LIGHT);
	float lit = smoothstep(-0.03, 0.03, d) * smoothstep(0.35, 0.60, ATTENUATION);
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : ATTENUATION;
	DIFFUSE_LIGHT += mix(shade * 0.60, vec3(1.0), lit) * LIGHT_COLOR / PI * 0.62 * reach;
}
