extends Node3D
## A ready place for a map. Small things far away are not drawn, so many places can stand together.
## The ceiling can go for a camera from above: set `roof` to false, or call show_roof(false).

## how far things are drawn, in times of their own size; 0 draws everything always
@export var reach := 42.0
@export var roof := true:
	set(v):
		roof = v
		show_roof(v)

func _ready() -> void:
	show_roof(roof)
	if reach > 0.0:
		for g: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
			var s := g.get_aabb().get_longest_axis_size() * g.global_basis.get_scale().x
			if s < 6.0 and g.visibility_range_end == 0.0:
				g.visibility_range_end = maxf(14.0, s * reach)

func show_roof(on: bool) -> void:
	for n in ["Ceiling", "CeilingBody", "OnCeiling"]:
		if has_node(n):
			get_node(n).visible = on

## Where the player starts, enemies stand or things to find lie: spots("start"), spots("enemy"), spots("item").
func spots(kind: String) -> Array[Marker3D]:
	var out: Array[Marker3D] = []
	if has_node("Spots"):
		for m in $Spots.get_children():
			if m is Marker3D and String(m.name).begins_with(kind):
				out.append(m)
	return out
