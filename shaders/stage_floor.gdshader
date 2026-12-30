shader_type spatial;
uniform float scroll_z = 0.0;
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 p = vec2(w.x, w.z - scroll_z);
	vec2 g = abs(fract(p - 0.5) - 0.5) / fwidth(p);
	float l = 1.0 - min(min(g.x, g.y), 1.0);
	vec2 g5 = abs(fract(p / 5.0 - 0.5) - 0.5) / fwidth(p / 5.0);
	float l5 = 1.0 - min(min(g5.x, g5.y), 1.0);
	float far = exp(-length(w.xz - CAMERA_POSITION_WORLD.xz) * 0.05);
	ALBEDO = vec3(0.115, 0.14, 0.185) + vec3(0.05) * l * far + vec3(0.07) * l5 * far;
	ROUGHNESS = 0.85;
	SPECULAR = 0.2;
}
