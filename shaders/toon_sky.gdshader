shader_type sky;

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

void sky() {
	float h = clamp(EYEDIR.y, 0.0, 1.0);
	vec3 c = mix(low, middle, smoothstep(0.0, 0.16, h));
	c = mix(c, top, smoothstep(0.12, 0.75, h));
	if (EYEDIR.y > 0.02) {
		vec2 p = EYEDIR.xz / (EYEDIR.y + 0.22) * 1.6 + vec2(TIME * 0.006, 0.0);
		float v = puffs(p);
		float t = 1.0 - cloudiness * 0.85;
		float a = smoothstep(t, t + 0.05, v) * smoothstep(0.03, 0.14, EYEDIR.y);
		float shade = smoothstep(t + 0.03, t + 0.10, puffs(p + LIGHT0_DIRECTION.xz * 0.14));
		c = mix(c, mix(cloud, cloud_shade, shade * 0.75), a);
	}
	if (LIGHT0_ENABLED && !AT_CUBEMAP_PASS) {
		float d = dot(EYEDIR, LIGHT0_DIRECTION);
		c = mix(c, vec3(1.0, 0.97, 0.82), smoothstep(0.9975, 0.9982, d));
		c += vec3(1.0, 0.85, 0.55) * smoothstep(0.93, 1.0, d) * 0.22;
	}
	if (stars > 0.0) {
		vec2 q = floor(EYEDIR.xz / (abs(EYEDIR.y) + 0.3) * 90.0);
		c += vec3(step(0.996, hash(q))) * stars * smoothstep(0.1, 0.4, h);
	}
	if (EYEDIR.y < 0.0) c = mix(low, middle * 0.75, smoothstep(0.0, -0.3, EYEDIR.y));
	COLOR = c;
}
