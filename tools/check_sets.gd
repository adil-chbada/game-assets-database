extends SceneTree
## Checks every kit and every place: godot --headless --path . -s tools/check_sets.gd
const ROOT := "res://model_library/"
var bad := 0
var pieces := 0

func _say(id: String, t: String) -> void:
	bad += 1
	print("BAD ", id, ": ", t)

func _initialize() -> void:
	await process_frame
	var kits := 0
	var places := 0
	for path: String in JSON.parse_string(FileAccess.get_file_as_string(ROOT + "index.json")):
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ROOT + path + "/model.json")) if path.begins_with("kits/") or path.begins_with("places/") else {}
		if d.is_empty(): continue
		if not FileAccess.file_exists(ROOT + path + "/card.jpg"): _say(d.id, "no picture")
		if d.versions[-1].get("vram", {}).is_empty(): _say(d.id, "no VRAM figure")
		if d.kind == "kits":
			kits += 1
			_kit(d, ROOT + path)
		else:
			places += 1
			await _place(d, ROOT + path)
	print("checked %d kits with %d pieces and %d places, %d problems" % [kits, pieces, places, bad])
	quit()

func _kit(d: Dictionary, dir: String) -> void:
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "/kit.json"))
	if info.pieces.size() != d.pieces: _say(d.id, "says %d pieces, has %d" % [d.pieces, info.pieces.size()])
	if not FileAccess.file_exists(dir + "/LICENSE.txt") and not d.id in ["interior", "crops", "guns", "buildings", "transport", "spaceships"]: _say(d.id, "no licence file")
	for p: Dictionary in info.pieces:
		pieces += 1
		var ps := load(dir + "/pieces/%s.scn" % p.id) as PackedScene
		if ps == null:
			_say(d.id, "cannot load " + p.id); continue
		var n := ps.instantiate()
		var ms := n.find_children("*", "MeshInstance3D", true, false)
		if d.id == "effects":
			if n.find_children("*", "CPUParticles3D", true, false).is_empty(): _say(d.id, p.id + " does nothing")
			n.free()
			continue
		if ms.is_empty(): _say(d.id, p.id + " is empty")
		for m: MeshInstance3D in ms:
			for s in m.mesh.get_surface_count():
				var x := m.get_active_material(s) if m.is_inside_tree() else m.mesh.surface_get_material(s)
				if x == null: _say(d.id, "%s has a side without a surface" % p.id)
		if n.find_children("*", "CollisionShape3D", true, false).is_empty(): _say(d.id, p.id + " has no body")
		if maxf(maxf(p.size[0], p.size[1]), p.size[2]) < 0.01: _say(d.id, p.id + " has no size")
		n.free()
	var lib := load(dir + "/grid.meshlib") as MeshLibrary
	if not d.id in ["turrets", "effects"] and (lib == null or lib.get_item_list().size() < info.pieces.size() * 0.4): _say(d.id, "grid has only %d" % (lib.get_item_list().size() if lib else 0))

func _place(d: Dictionary, dir: String) -> void:
	var ps := load(dir + "/%s.tscn" % d.id) as PackedScene
	if ps == null:
		_say(d.id, "cannot load"); return
	var n := ps.instantiate() as Node3D
	root.add_child(n)
	await physics_frame
	await physics_frame
	var space := (n.get_world_3d()).direct_space_state
	var nm: NavigationMesh = (n.get_node("Walk") as NavigationRegion3D).navigation_mesh
	var vs := nm.get_vertices()
	if n.spots("start").size() != 1: _say(d.id, "%d starts" % n.spots("start").size())
	if n.spots("enemy").is_empty(): _say(d.id, "no enemy spots")
	for m: Marker3D in n.get_node("Spots").get_children():
		# there is ground under the feet, and nothing in the way of a person of 1.75 m
		var q := PhysicsRayQueryParameters3D.create(m.position + Vector3.UP * 1.0, m.position - Vector3.UP * 1.5)
		var hit := space.intersect_ray(q)
		if hit.is_empty(): _say(d.id, "%s has no ground" % m.name); continue
		if String(m.name).begins_with("way") or String(m.name).begins_with("item"): continue
		var c := CapsuleShape3D.new()
		c.radius = 0.28
		c.height = 1.6
		var s := PhysicsShapeQueryParameters3D.new()
		s.shape = c
		s.transform.origin = hit.position + Vector3.UP * 1.02
		var in_ := space.intersect_shape(s, 1)
		if in_.size() > 0: _say(d.id, "%s stands inside %s" % [m.name, in_[0].collider.get_parent().name])
		var near := INF
		for i in nm.get_polygon_count():
			var g := nm.get_polygon(i)
			for k in range(1, g.size() - 1):
				var a: Vector3 = vs[g[0]]
				var b: Vector3 = vs[g[k]]
				var e: Vector3 = vs[g[k + 1]]
				var w := Geometry3D.get_triangle_barycentric_coords(hit.position, a, b, e)
				if w.x >= 0.0 and w.y >= 0.0 and w.z >= 0.0: near = minf(near, absf((hit.position - a).dot((b - a).cross(e - a).normalized())))
				for q2: Array in [[a, b], [b, e], [e, a]]: near = minf(near, Geometry3D.get_closest_point_to_segment(hit.position, q2[0], q2[1]).distance_to(hit.position))
		if near > 2.0: _say(d.id, "%s is %.1f m from the way enemies walk" % [m.name, near])
	# you do not begin with your nose to a wall, or with your back to everything
	for st: Marker3D in n.spots("start").slice(0, 1):
		var look := Vector3(sin(st.rotation.y + PI), 0, cos(st.rotation.y + PI))
		var eye := st.position + Vector3.UP * 1.2
		var wall := space.intersect_ray(PhysicsRayQueryParameters3D.create(eye, eye + look * 2.0))
		if wall: _say(d.id, "the start looks at %s" % wall.collider.get_parent().name)
		var mid := Vector3.ZERO
		var rest: Array = n.spots("enemy") + n.spots("item")
		for m: Marker3D in rest: mid += m.position / rest.size()
		if (mid - st.position).slide(Vector3.UP).normalized().dot(look) < -0.2: _say(d.id, "the start looks away from everything")
	# from the start you can walk to every enemy and every thing
	var map := NavigationServer3D.map_create()
	NavigationServer3D.map_set_use_async_iterations(map, false)
	NavigationServer3D.map_set_cell_size(map, nm.cell_size)
	NavigationServer3D.map_set_cell_height(map, nm.cell_height)
	NavigationServer3D.map_set_active(map, true)
	var reg := NavigationServer3D.region_create()
	NavigationServer3D.region_set_use_async_iterations(reg, false)
	NavigationServer3D.region_set_navigation_mesh(reg, nm)
	NavigationServer3D.region_set_map(reg, map)
	NavigationServer3D.map_force_update(map)
	var from: Vector3 = n.spots("start")[0].position if n.spots("start").size() > 0 else Vector3.ZERO
	# (a course of jumps has no way to walk, a boxing ring has ropes)
	for m: Marker3D in (n.spots("enemy") + n.spots("item") if not d.id in ["place_platformer", "place_ring"] else []):
		var way := NavigationServer3D.map_get_path(map, from, m.position, true)
		var far := INF if way.is_empty() else (way[-1] - m.position).slide(Vector3.UP).length()
		if far > 1.6 or not way.is_empty() and absf(way[-1].y - m.position.y) > 2.2: _say(d.id, "no way from the start to %s, %.1f m short, at %s" % [m.name, far, way[-1].snapped(Vector3.ONE * 0.1) if way else "-"])
	NavigationServer3D.free_rid(reg)
	NavigationServer3D.free_rid(map)
	n.free()
