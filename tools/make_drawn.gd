extends SceneTree
## The drawn materials of the anime places: godot --headless --path . -s tools/make_drawn.gd
const L := { # name: colour, second colour, pattern, size, glow
	"ink_road": ["#7f86a0", "#767d98", 6, Vector2(1.6, 1.6)], "ink_line": ["#f4f4f8", "#ffffff", 0, Vector2.ONE], "ink_kerb": ["#c9ccd8", "#a2a6ba", 1, Vector2(1.0, 3.0)],
	"ink_pave": ["#d9cfc6", "#b9aca8", 1, Vector2(0.4, 0.2)], "ink_block": ["#cfccd2", "#a09fb0", 1, Vector2(0.4, 0.2)], "ink_yard": ["#e8d3a6", "#dfc592", 6, Vector2(2.4, 2.4)],
	"ink_grass": ["#8fd062", "#78bd58", 6, Vector2(1.1, 1.1)], "ink_petals": ["#f9c6d8", "#f3aac6", 6, Vector2(0.25, 0.25)], "ink_water": ["#7fd0ee", "#a9e6f8", 6, Vector2(1.8, 0.5)],
	"ink_wall_cream": ["#fbf1dc", "#e6d6bc", 3, Vector2(3.0, 1.0)], "ink_wall_blue": ["#c4dcef", "#a6c3dc", 3, Vector2(0.25, 1.0)], "ink_wall_rose": ["#f6d4cb", "#e2b5ad", 3, Vector2(0.25, 1.0)], "ink_wall_white": ["#f7f7fb", "#dcdfea", 7, Vector2(3.0, 3.3)],
	"ink_roof_blue": ["#4d6a9c", "#33456f", 2, Vector2(0.32, 0.36)], "ink_roof_red": ["#c7664e", "#8d3f38", 2, Vector2(0.32, 0.36)], "ink_roof_grey": ["#767b90", "#50546b", 2, Vector2(0.32, 0.36)],
	"ink_wood": ["#c68a55", "#94603a", 3, Vector2(0.16, 1.0)], "ink_wood_dark": ["#7a4f38", "#573628", 3, Vector2(0.16, 1.0)], "ink_floor": ["#e3b57c", "#c49460", 3, Vector2(0.18, 1.0)],
	"ink_glass": ["#bfe8fb", "#6fb3e0", 5, Vector2(1.9, 1.3), 0.12], "ink_glass_warm": ["#fff0c0", "#ffcf7a", 5, Vector2(1.9, 1.3), 0.35], "ink_frame": ["#ffffff", "#ffffff", 0, Vector2.ONE],
	"ink_metal": ["#9aa3b5", "#9aa3b5", 0, Vector2.ONE], "ink_dark": ["#3b3f55", "#3b3f55", 0, Vector2.ONE], "ink_red": ["#e0483e", "#e0483e", 0, Vector2.ONE], "ink_blue": ["#3b7fd1", "#3b7fd1", 0, Vector2.ONE], "ink_yellow": ["#ffd24a", "#ffd24a", 0, Vector2.ONE], "ink_green": ["#3f8f6a", "#3f8f6a", 0, Vector2.ONE],
	"ink_awning": ["#e4574a", "#fff6ea", 4, Vector2(0.6, 1.0)], "ink_awning_blue": ["#3f86c9", "#fff6ea", 4, Vector2(0.6, 1.0)], "ink_hedge": ["#5cab52", "#4a9549", 6, Vector2(0.3, 0.3)], "ink_track": ["#d9775a", "#cf6c52", 6, Vector2(2.0, 2.0)],
	"ink_lamp": ["#fff7d8", "#fff7d8", 0, Vector2.ONE, 1.0], "ink_board": ["#3d6b55", "#457660", 6, Vector2(1.4, 0.8)],
}
func _initialize() -> void:
	for n: String in L:
		var m := ShaderMaterial.new()
		m.resource_name = n
		m.shader = load("res://model_library/shared/drawn.gdshader")
		var a: Array = L[n]
		m.set_shader_parameter("color", Color(String(a[0])))
		m.set_shader_parameter("line", Color(String(a[1])))
		m.set_shader_parameter("pattern", a[2])
		m.set_shader_parameter("size", a[3])
		if a.size() > 4: m.set_shader_parameter("glow", a[4])
		DirAccess.make_dir_recursive_absolute("res://model_library/materials/" + n)
		ResourceSaver.save(m, "res://model_library/materials/%s/%s.tres" % [n, n])
	quit()
