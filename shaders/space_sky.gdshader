shader_type sky;
float hash(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float noise(vec3 p) {
	vec3 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z);
}
void sky() {
	vec3 d = EYEDIR;
	float n = noise(d * 2.2) * 0.6 + noise(d * 5.1 + 4.0) * 0.4;
	vec3 c = mix(vec3(0.010, 0.016, 0.038), vec3(0.030, 0.034, 0.075), smoothstep(0.35, 0.8, n));
	c += vec3(0.008, 0.020, 0.032) * smoothstep(0.55, 0.85, noise(d * 3.3 + 9.0));
	for (int k = 0; k < 2; k++) {
		float s = k == 0 ? 90.0 : 170.0;
		vec3 p = d * s;
		vec3 i = floor(p);
		float h = hash(i + float(k) * 17.0);
		if (h > 0.985) {
			vec3 o = vec3(hash(i + 1.0), hash(i + 2.0), hash(i + 3.0)) * 0.6 + 0.2;
			float r = length(fract(p) - o);
			float b = (h - 0.985) / 0.015;
			c += mix(vec3(0.7, 0.8, 1.0), vec3(1.0, 0.88, 0.7), hash(i + 5.0)) * smoothstep(0.22, 0.0, r) * (0.3 + b);
		}
	}
	COLOR = c;
}
