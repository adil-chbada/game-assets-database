// The usual skin and clothes, with another colour where hair is painted on the same picture. Used only while a colour is chosen.
shader_type spatial;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D orm_tex : hint_default_white, filter_linear_mipmap;
uniform sampler2D hair_mask : filter_linear, repeat_disable, hint_default_black;
uniform vec4 albedo : source_color = vec4(1.0);
uniform float roughness = 1.0;
uniform float metallic = 0.0;
uniform float hair_level = 0.02;
uniform vec4 dye : source_color = vec4(1.0, 1.0, 1.0, 0.0);

void fragment() {
	vec3 c = texture(albedo_tex, UV).rgb * albedo.rgb;
	vec3 o = texture(orm_tex, UV).rgb;
	float k = texture(hair_mask, UV).r * dye.a;
	ALBEDO = mix(c, dye.rgb * clamp(pow(dot(c, vec3(0.3, 0.6, 0.1)) / max(hair_level, 0.002), 0.6), 0.4, 1.7), k);
	NORMAL_MAP = texture(normal_tex, UV).rgb;
	ROUGHNESS = o.g * roughness;
	METALLIC = o.b * metallic;
}
