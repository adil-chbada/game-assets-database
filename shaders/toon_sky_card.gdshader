// The drawn sky painted once on a picture, for phones. Made from toon_sky.gdshader by tools/android/sky_card.py.
shader_type canvas_item;
render_mode unshaded;
uniform vec3 sun_dir = vec3(0.0, 1.0, 0.0);

uniform vec3 top : source_color = vec3(0.16, 0.45, 0.88);
uniform vec3 middle : source_color = vec3(0.45, 0.76, 0.96);
uniform vec3 low : source_color = vec3(0.98, 0.90, 0.76);
uniform vec3 cloud : source_color = vec3(1.0, 1.0, 1.0);
uniform vec3 cloud_shade : source_color = vec3(0.78, 0.86, 0.96);
uniform float cloudiness : hint_range(0.0, 1.0) = 0.45;
uniform float stars = 0.0;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float puffs(vec2 p) {
	float v = noise(p) * 0.5 + noise(p * 2.1 + 3.0) * 0.3 + noise(p * 4.3 + 9.0) * 0.2;
	return v;
}

vec3 lin(vec3 s) { return mix(s / 12.92, pow((s + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), s)); }

void fragment() {
	float up = (0.5 - UV.y) * PI;
	float round_ = (UV.x - 0.5) * TAU;
	vec3 dir = vec3(sin(round_) * cos(up), sin(up), -cos(round_) * cos(up));
	float h = clamp(dir.y, 0.0, 1.0);
	vec3 c = mix(lin(low), lin(middle), smoothstep(0.0, 0.16, h));
	c = mix(c, lin(top), smoothstep(0.12, 0.75, h));
	if (dir.y > 0.02) {
		vec2 p = dir.xz / (dir.y + 0.22) * 1.6 + vec2(0.0 * 0.006, 0.0);
		float v = puffs(p);
		float t = 1.0 - cloudiness * 0.85;
		float a = smoothstep(t, t + 0.05, v) * smoothstep(0.03, 0.14, dir.y);
		float shade = smoothstep(t + 0.03, t + 0.10, puffs(p + sun_dir.xz * 0.14));
		c = mix(c, mix(lin(cloud), lin(cloud_shade), shade * 0.75), a);
	}
	if (true) {
		float d = dot(dir, sun_dir);
		c = mix(c, vec3(1.0, 0.97, 0.82), smoothstep(0.9975, 0.9982, d));
		c += vec3(1.0, 0.85, 0.55) * smoothstep(0.93, 1.0, d) * 0.22;
	}
	if (stars > 0.0) {
		vec2 q = floor(dir.xz / (abs(dir.y) + 0.3) * 90.0);
		c += vec3(step(0.996, hash(q))) * stars * smoothstep(0.1, 0.4, h);
	}
	if (dir.y < 0.0) c = mix(lin(low), lin(middle) * 0.75, smoothstep(0.0, -0.3, dir.y));
	COLOR = vec4(mix(c * 12.92, pow(max(c, vec3(0.0031308)), vec3(1.0 / 2.4)) * 1.055 - 0.055, step(vec3(0.0031308), c)), 1.0);
}
