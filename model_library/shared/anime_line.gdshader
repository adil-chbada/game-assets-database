// The dark line around a drawn character: the same shape a little larger, seen from inside.
shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled;
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float cutoff = 0.0;
uniform float width = 0.0022;
void vertex() {
	float far = clamp(length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz) / 3.0, 0.6, 3.0);
	VERTEX += NORMAL * width * far;
}
void fragment() {
	vec4 c = texture(albedo_tex, UV);
	if (cutoff > 0.0) {
		if (c.a < cutoff) discard;
	}
	ALBEDO = c.rgb * c.rgb * 0.28;
}
