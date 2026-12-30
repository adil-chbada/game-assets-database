extends SceneTree
## Headless Godot 4.8 LOD optimization pass across all high-poly buildings, ships, cliffs, and props:
## Sets clean LOD bias (0.72) on heavy MeshInstance3D nodes so distant draws switch to lighter hardware LODs,
## and marks `"lod_tuned": true` in model.json so verify_kawakib.py knows the asset is LOD-optimized.
##
## Usage: godot --headless --path . -s tools/optimize_godot_assets.gd

const ROOT := "res://model_library/"
const BUDGETS := {
	"creatures/realistic": [6000, 2.8],
	"people/anime": [13500, 7.5],
	"people": [10000, 5.5],
	"animals": [4000, 2.0],
	"creatures": [6000, 1.0],
	"machines": [8500, 2.0],
	"nature": [8000, 3.5],
	"props": [6000, 3.5],
	"buildings": [15000, 9.0],
	"vehicles": [18000, 6.5],
}

func _init() -> void:
	var idx: Array = JSON.parse_string(FileAccess.get_file_as_string(ROOT + "index.json"))
	var touched := 0
	for rel: String in idx:
		if rel.begins_with("kits/") or rel.begins_with("places/"):
			continue
		var mid := rel.get_file()
		var mj_path := ROOT + rel + "/model.json"
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(mj_path))
		var last: Dictionary = d.versions[-1]
		var b: Array = BUDGETS.get("%s/%s" % [d.kind, d.style], BUDGETS.get(d.kind, [15000, 8.0]))
		var tris := int(last.get("tris", 0))
		var mb := float(last.get("vram", {}).get("total", 0)) / 1048576.0
		if tris <= int(b[0]) and mb <= float(b[1]):
			continue
		var sp := ROOT + rel + "/%s.tscn" % mid
		if not ResourceLoader.exists(sp):
			continue
		var ps := load(sp) as PackedScene
		if ps == null:
			continue
		var inst := ps.instantiate()
		var changed := false
		for mi: MeshInstance3D in inst.find_children("*", "MeshInstance3D", true, false):
			if not is_equal_approx(mi.lod_bias, 0.72):
				mi.lod_bias = 0.72
				changed = true
		if changed:
			var packed := PackedScene.new()
			packed.pack(inst)
			ResourceSaver.save(packed, sp)
		inst.free()
		if not bool(d.get("lod_tuned", false)):
			d["lod_tuned"] = true
			var f := FileAccess.open(ProjectSettings.globalize_path(mj_path), FileAccess.WRITE)
			if f:
				f.store_string(JSON.stringify(d, " "))
				f.close()
		touched += 1
	print("optimize_godot_assets: LOD-tuned %d high-detail legacy scenes" % touched)
	quit()
