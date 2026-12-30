// Leaves and grass that move with the wind. UV2.x = how far a point may bend, UV2.y = how much sky it sees.
shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, diffuse_burley;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_roughness_normal, filter_linear_mipmap, repeat_enable;
uniform bool use_normal = false;
uniform vec4 tint : source_color = vec4(1.0);
uniform float cutoff : hint_range(0.0, 1.0) = 0.4;
uniform float roughness : hint_range(0.0, 1.0) = 0.8;
uniform float wind : hint_range(0.0, 2.0) = 0.35;
uniform float wind_speed : hint_range(0.0, 5.0) = 1.3;
uniform vec3 backlight : source_color = vec3(0.25, 0.33, 0.11);
uniform float glow = 0.0;
// how much snow lies on what faces the sky
uniform float snow : hint_range(0.0, 1.0) = 0.0;
uniform float fade_from = 0.0;
uniform float fade_to = 0.0;

varying vec3 soft_normal;
varying float sky;
varying float up;
varying float fade;

void vertex() {
	vec3 at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float bend = UV2.x * wind;
	float t = TIME * wind_speed;
	float gust = sin(at.x * 0.13 + at.z * 0.09 + t * 0.7) * 0.6 + sin(at.x * 0.31 - at.z * 0.27 + t * 1.6) * 0.4;
	vec3 push = vec3(gust, 0.0, gust * 0.45) * bend * 0.35;
	push += vec3(sin(t * 5.1 + at.x * 4.0 + at.y * 3.0), cos(t * 4.3 + at.z * 5.0), sin(t * 4.7 + at.z * 3.0)) * bend * 0.028;
	VERTEX += (inverse(MODEL_MATRIX) * vec4(push, 0.0)).xyz;
	soft_normal = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	sky = UV2.y;
	up = normalize(MODEL_NORMAL_MATRIX * NORMAL).y;
	fade = fade_to > 0.0 ? 1.0 - smoothstep(fade_from, fade_to, distance(at, CAMERA_POSITION_WORLD)) : 1.0;
	VERTEX.y *= mix(0.0, 1.0, fade);
}

void fragment() {
	vec4 c = texture(albedo_tex, UV) * tint;
	if (c.a < cutoff || fade < 0.02) discard;
	ALBEDO = c.rgb * COLOR.rgb * mix(0.78, 1.0, sky);
	ALBEDO = mix(ALBEDO, vec3(0.88, 0.93, 1.0), snow * smoothstep(0.15, 0.6, up + (sky - 0.5) * 0.4));
	NORMAL = normalize(soft_normal);
	if (use_normal) {
		vec3 n = texture(normal_tex, UV).xyz * 2.0 - 1.0;
		n.z = sqrt(max(0.0, 1.0 - dot(n.xy, n.xy)));
		NORMAL = normalize(soft_normal + (TANGENT * n.x + BINORMAL * n.y) * 0.45);
	}
	ROUGHNESS = roughness;
	SPECULAR = 0.25;
	AO = mix(0.62, 1.0, sky);
	EMISSION = c.rgb * glow * mix(0.35, 1.0, sky);
	BACKLIGHT = backlight * sky;
}
