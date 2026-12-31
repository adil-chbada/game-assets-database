extends SceneTree
## Builds the ready places: godot --headless --path . -s tools/make_places.gd [-- id ...]
const Kit := preload("res://tools/place_kit.gd")
var index := {}

func _initialize() -> void:
	await process_frame
	for p: String in JSON.parse_string(FileAccess.get_file_as_string("res://model_library/index.json")):
		index[p.get_file()] = p
	var only := OS.get_cmdline_user_args()
	for part: String in ["real", "toon", "wild", "more", "in", "anime", "wave7"]:
		var f := "res://tools/places_%s.gd" % part
		if not ResourceLoader.exists(f):
			continue
		var g: Object = load(f).new()
		for id: String in g.LIST:
			if only.size() > 0 and not id in only:
				continue
			var k: Object = Kit.new(id, index, hash(id) % 1000)
			g.call(id, k)
			var r: Dictionary = k.save()
			print("%s: %d things, %d kinds of models, %s triangles, %d draws, %d spots, %d walk polygons" % [id, r.things, r.uses.size(), r.tris, r.draws, r.spots, r.walk])
	quit()
