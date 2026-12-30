class_name LibraryHold
## Puts a thing in the hand of a person of the library, the right way round.
##   LibraryHold.gun(person, preload("res://model_library/props/pistol/pistol.tscn"))
## The grip goes in the palm and the barrel looks where the person aims, whatever their size.
## tip(person) is where the shot leaves the barrel.
##   LibraryHold.tool(person, preload("res://model_library/props/axe/axe.tscn"))
## The handle lies across the palm, the head stands out on the side of the thumb, the edge looks forward.

##   LibraryHold.wear(person, preload("res://model_library/kits/wear/pieces/head_cap.scn"))
## A thing of the kit `wear` sits on the head, or on the back if its name begins with back_, sized to the person.

static func gun(person: Node3D, what: PackedScene, clip := "pistol_aim", bone := "RightHand") -> Node3D:
	var sk: Skeleton3D = null
	for s: Skeleton3D in person.find_children("*", "Skeleton3D", true, false):
		if s.find_bone(bone) >= 0: sk = s
	var aps := person.find_children("*", "AnimationPlayer", true, false)
	if sk == null or aps.is_empty() or not (aps[0] as AnimationPlayer).has_animation(clip): return null
	# where the hand is while aiming; the arm shows where to
	var a := (aps[0] as AnimationPlayer).get_animation(clip)
	var pose := {}
	for i in a.get_track_count():
		var b := sk.find_bone(a.track_get_path(i).get_concatenated_subnames())
		if b < 0: continue
		var t: Transform3D = pose.get(b, sk.get_bone_rest(b))
		if a.track_get_type(i) == Animation.TYPE_ROTATION_3D: t.basis = Basis(a.rotation_track_interpolate(i, 0.0))
		elif a.track_get_type(i) == Animation.TYPE_POSITION_3D: t.origin = a.position_track_interpolate(i, 0.0)
		pose[b] = t
	var at := func(b: int) -> Transform3D:
		var t := Transform3D()
		while b >= 0:
			t = pose.get(b, sk.get_bone_rest(b)) * t
			b = sk.get_bone_parent(b)
		return t
	var hand: Transform3D = at.call(sk.find_bone(bone))
	var side := bone.trim_suffix("Hand")
	var knuckle := sk.find_bone(side + "MiddleProximal")
	var finger: Vector3 = (at.call(knuckle) as Transform3D).origin if knuckle >= 0 else hand * Vector3(0, 0.09, 0)
	var thumb := sk.find_bone(side + "ThumbMetacarpal")
	var palm: Vector3 = hand.origin.lerp(finger, 0.75)
	if thumb >= 0: palm = palm.lerp((at.call(thumb) as Transform3D).origin, 0.25)
	# people look to +Z, hands made for a camera to -Z
	var to_sk := person.global_transform.affine_inverse() * sk.global_transform if person.is_inside_tree() else sk.transform
	var front := to_sk.basis.inverse() * Vector3(0, 0, 1 if person.find_children("Arms", "MeshInstance3D", true, false).is_empty() else -1)
	var up := to_sk.basis.inverse() * Vector3.UP
	var b := Basis(up.cross(front).normalized(), up.normalized(), front.normalized())
	var h := BoneAttachment3D.new()
	h.name = "Held"
	sk.add_child(h)
	h.bone_name = bone
	var n: Node3D = what.instantiate()
	for c: CollisionObject3D in n.find_children("*", "CollisionObject3D", true, false): c.queue_free()
	h.add_child(n)
	n.name = "Gun"
	var box := AABB()
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): box = box.merge(m.transform * m.get_aabb())
	# long side is the barrel; the grip hangs under its back end
	var turned := Basis()
	if box.size.x > box.size.z: turned = Basis(Vector3.UP, -PI / 2.0)
	var scale := minf(1.0, 0.24 / maxf(box.size.x, box.size.z)) if box.get_longest_axis_size() > 0.3 else 1.0
	var grip := Vector3(box.get_center().x, box.position.y + box.size.y * 0.42, box.position.z + box.size.z * 0.2) if box.size.x <= box.size.z else Vector3(box.position.x + box.size.x * 0.2, box.position.y + box.size.y * 0.42, box.get_center().z)
	var g := Transform3D(b * turned * Basis.from_scale(Vector3.ONE * scale), Vector3.ZERO)
	g.origin = palm - g.basis * grip
	n.transform = hand.affine_inverse() * g
	var tip_ := Marker3D.new()
	tip_.name = "Tip"
	n.add_child(tip_)
	tip_.position = Vector3(box.get_center().x, box.end.y - box.size.y * 0.15, box.end.z) if box.size.x <= box.size.z else Vector3(box.end.x, box.end.y - box.size.y * 0.15, box.get_center().z)
	return n

static func tip(person: Node3D) -> Vector3:
	var t := person.find_children("Tip", "Marker3D", true, false)
	return (t[0] as Marker3D).global_position if not t.is_empty() else person.global_position + Vector3.UP * 1.2

static func tool(person: Node3D, what: PackedScene, bone := "RightHand") -> Node3D:
	var sk: Skeleton3D = null
	for s: Skeleton3D in person.find_children("*", "Skeleton3D", true, false):
		if s.find_bone(bone) < 0 and s.find_bone("Fist.R") >= 0: bone = "Fist.R"
		if s.find_bone(bone) >= 0: sk = s
	if sk == null: return null
	var side := bone.trim_suffix("Hand")
	var rest := func(b: String, or_: Vector3) -> Vector3:
		var i := sk.find_bone(b)
		return sk.get_bone_global_rest(i).origin if i >= 0 else or_
	var hand := sk.get_bone_global_rest(sk.find_bone(bone))
	var elbow: Vector3 = rest.call("LowerArm.R" if bone == "Fist.R" else side + "LowerArm", hand.origin + Vector3.UP * 0.2)
	var reach := (hand.origin - elbow).length()
	var out: Vector3 = (rest.call(side + "MiddleProximal", hand.origin + (hand.origin - elbow) * 0.35) as Vector3) - hand.origin
	var index: Vector3 = rest.call(side + "IndexProximal", Vector3.INF)
	var little: Vector3 = rest.call(side + "LittleProximal", rest.call(side + "RingProximal", Vector3.INF))
	# from the little finger to the thumb; a hand with no fingers holds it to the front
	var along := (index - little) if index != Vector3.INF and little != Vector3.INF else Vector3(0, 0, 1)
	var edge := out.normalized()
	along = (along - edge * along.dot(edge)).normalized()
	var palm_side := along.cross(edge) * (1.0 if side != "Left" else -1.0)
	var n: Node3D = what.instantiate()
	for c: CollisionObject3D in n.find_children("*", "CollisionObject3D", true, false): c.queue_free()
	var pts := PackedVector3Array()
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var t := Transform3D()
		var p: Node = m
		while p != n:
			t = (p as Node3D).transform * t
			p = p.get_parent()
		if m.mesh: pts.append_array(t * m.mesh.get_faces())
	if pts.is_empty(): return null
	var box := AABB(pts[0], Vector3.ZERO)
	for v in pts: box = box.expand(v)
	# the grip is at the foot of the thing; the heavy side of its head is the edge
	var long := box.size.max_axis_index()
	var y := Vector3.ZERO
	y[long] = 1.0
	var foot := Vector3.ZERO
	var top := Vector3.ZERO
	var nf := 0
	var nt := 0
	for v in pts:
		var k := (v[long] - box.position[long]) / box.size[long]
		if k < 0.3:
			foot += v
			nf += 1
		elif k > 0.7:
			top += v
			nt += 1
	foot /= maxi(nf, 1)
	top /= maxi(nt, 1)
	var lean := top - foot
	lean[long] = 0.0
	if lean.length() < box.size[long] * 0.012: # the same on both sides: the wide way is the edge
		lean = Vector3.ZERO
		var w := (long + 1) % 3 if box.size[(long + 1) % 3] > box.size[(long + 2) % 3] else (long + 2) % 3
		lean[w] = 1.0
	lean = lean.normalized()
	var from := Basis(lean.cross(y), y, lean)
	var to := Basis(edge.cross(along), along, edge)
	var grown := clampf(reach / 0.27, 0.3, 1.6) # small people get small tools
	var h := BoneAttachment3D.new()
	h.name = "Held"
	sk.add_child(h)
	h.bone_name = bone
	h.add_child(n)
	n.name = "Tool"
	foot[long] = box.position[long] + minf(box.size[long] * 0.17, 0.14)
	var g := Transform3D(to * from.inverse() * Basis.from_scale(Vector3.ONE * grown), Vector3.ZERO)
	var palm := hand.origin + out * 0.85 + palm_side.normalized() * reach * 0.12
	g.origin = palm - g.basis * foot
	n.transform = hand.affine_inverse() * g
	return n

static func wear(person: Node3D, what: PackedScene, size := 1.0) -> Node3D:
	var n: Node3D = what.instantiate()
	var back := what.resource_path.get_file().begins_with("back_")
	var sk: Skeleton3D = null
	var bone := -1
	for s: Skeleton3D in person.find_children("*", "Skeleton3D", true, false):
		for b: String in (["UpperChest", "Chest", "Spine", "Torso", "torso", "Abdomen", "Body", "body"] if back else ["Head", "head"]):
			if s.find_bone(b) >= 0:
				sk = s
				bone = s.find_bone(b)
				break
	if sk == null:
		n.free()
		return null
	# the corners of the body that follow this bone, standing at rest, looking to +Z
	var up := sk.transform
	var q := sk.get_parent()
	while q != person and q is Node3D:
		up = (q as Node3D).transform * up
		q = q.get_parent()
	var pts := PackedVector3Array()
	var arms := [sk.find_bone("LeftShoulder"), sk.find_bone("RightShoulder"), sk.find_bone("Chest"), sk.find_bone("Spine")].filter(func(b: int) -> bool: return b >= 0)
	for m: MeshInstance3D in person.find_children("*", "MeshInstance3D", true, false):
		if m.skin == null or m.mesh == null: continue
		for i in m.mesh.get_surface_count():
			var a := m.mesh.surface_get_arrays(i)
			if a[Mesh.ARRAY_BONES] == null: continue
			var w := (a[Mesh.ARRAY_WEIGHTS] as PackedFloat32Array)
			var per := w.size() / (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
			var mine := {}
			for b in m.skin.get_bind_count():
				var name_ := m.skin.get_bind_name(b)
				var j := sk.find_bone(name_) if name_ != "" else m.skin.get_bind_bone(b)
				if j == bone or (back and j in arms): mine[b] = up * sk.get_bone_global_rest(j) * m.skin.get_bind_pose(b)
			if mine.is_empty(): continue
			for v in (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size():
				for c in per:
					if w[v * per + c] > 0.3 and mine.has(a[Mesh.ARRAY_BONES][v * per + c]):
						pts.append(mine[a[Mesh.ARRAY_BONES][v * per + c]] * a[Mesh.ARRAY_VERTEX][v])
						break
	if pts.size() < 8:
		n.free()
		return null
	var box := AABB(pts[0], Vector3.ZERO)
	for v in pts: box = box.expand(v)
	var at := Transform3D()
	if back:
		var tall := (up * sk.get_bone_global_rest(sk.find_bone("Head"))).origin.y if sk.find_bone("Head") >= 0 else box.end.y
		var k := clampf(tall / 1.5, 0.35, 1.6) * size
		var y := (up * sk.get_bone_global_rest(bone)).origin.y + 0.10 * k
		var z := 1e9 # the furthest back at that height, near the middle
		for v in pts:
			if absf(v.y - y) < 0.17 * k and absf(v.x - box.get_center().x) < 0.12 * k: z = minf(z, v.z)
		at = Transform3D(Basis.from_scale(Vector3.ONE * k), Vector3(box.get_center().x, y, z if z < 1e8 else box.position.z))
	else:
		# the upper part of the head, where the skull is: long hair hangs below it
		var wide := []
		var deep := []
		for v in pts:
			if v.y > box.end.y - box.size.y * 0.42:
				wide.append(absf(v.x - box.get_center().x))
				deep.append(v.z)
		wide.sort()
		deep.sort()
		var kw: float = wide[int((wide.size() - 1) * 0.97)] / 0.079
		var z0: float = deep[int((deep.size() - 1) * 0.02)]
		var z1: float = deep[int((deep.size() - 1) * 0.98)]
		var kd := (z1 - z0) / 0.200
		var k := maxf(kw, kd * 0.97) * size
		var mid := box.end.y - 0.108 * k
		if what.resource_path.get_file().begins_with("face_"): # from the chin, so that high hair does not count
			var chin := 1e9
			for v in pts:
				if absf(v.x - box.get_center().x) < 0.03 * kw and v.z > lerpf(z0, z1, 0.72): chin = minf(chin, v.y)
			if chin < 1e8: mid = minf(mid, chin + 0.121 * k)
		at = Transform3D(Basis.from_scale(Vector3(maxf(kw, k * 0.92) * size, k, k)), Vector3(box.get_center().x, mid, (z0 + z1) * 0.5))
	var h := BoneAttachment3D.new()
	h.name = "Worn"
	sk.add_child(h)
	h.bone_name = sk.get_bone_name(bone)
	for c: CollisionObject3D in n.find_children("*", "CollisionObject3D", true, false): c.queue_free()
	h.add_child(n)
	n.transform = (up * sk.get_bone_global_rest(bone)).affine_inverse() * at
	return n
