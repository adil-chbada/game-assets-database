extends Node3D
## A box of pieces. In code: `const Kit := preload("res://model_library/shared/kit.gd")` then
## `add_child(Kit.piece("city_roads", "road_straight"))`. Kit.names("city_roads") lists them, Kit.find("tree") looks in all.
## As a scene it lays every piece on the ground so you can walk among them or pick with the mouse in the editor.
## To paint a map: a GridMap with `mesh_library` = kits/<kit>/grid.meshlib.

const ROOT := "res://model_library/kits/"

@export var kit := ""
## leave a word here to see only the pieces with it in their name
@export var only := ""
@export var room := 1.0

static func info(k: String) -> Dictionary:
	var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(ROOT + k + "/kit.json"))
	return v if v is Dictionary else {}

static func names(k: String) -> PackedStringArray:
	var out := PackedStringArray()
	for p: Dictionary in info(k).get("pieces", []):
		out.append(p.id)
	return out

static func piece(k: String, what: String) -> Node3D:
	return (load(ROOT + "%s/pieces/%s.scn" % [k, what]) as PackedScene).instantiate()

## Every piece with this word in its name, as [kit, piece].
static func find(word: String) -> Array:
	var out := []
	for k in DirAccess.get_directories_at(ROOT):
		for n in names(k):
			if word.to_lower() in n:
				out.append([k, n])
	return out

func _ready() -> void:
	if kit == "":
		return
	var all: Array = info(kit).get("pieces", []).filter(func(p: Dictionary) -> bool: return only == "" or only in p.id)
	var area := 0.0
	for p: Dictionary in all:
		area += (p.size[0] + room) * (p.size[2] + room)
	var wide := maxf(8.0, sqrt(area) * 1.25)
	var x := 0.0
	var z := 0.0
	var deep := 0.0
	for p: Dictionary in all:
		if x > 0.0 and x + p.size[0] > wide:
			x = 0.0
			z -= deep + room
			deep = 0.0
		var n := piece(kit, p.id)
		n.name = String(p.id).to_pascal_case()
		n.position = Vector3(x + p.size[0] * 0.5 - p.at[0] - wide * 0.5, -minf(p.low, 0.0), z - p.size[2] * 0.5 - p.at[1])
		add_child(n)
		x += p.size[0] + room
		deep = maxf(deep, p.size[2])
