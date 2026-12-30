shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
uniform vec4 color : source_color = vec4(1.0, 0.8, 0.3, 1.0);
uniform float radius = 0.42;
uniform float width = 0.02;
void fragment() {
	float d = abs(length(UV - 0.5) - radius);
	float a = 1.0 - smoothstep(width * 0.6, width, d);
	ALBEDO = color.rgb;
	ALPHA = a * color.a;
}
