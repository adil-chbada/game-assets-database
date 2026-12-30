class_name LibraryCar
## The cars of the library: another colour, wheels that turn, the front ones that steer.
##   LibraryCar.paint(car, Color.WHITE)
##   LibraryCar.roll(car, speed * delta)   every frame, speed in metres per second
##   LibraryCar.steer(car, 0.4)            in radians, plus is left

static func paint(car: Node, colour: Color, dirt := -1.0) -> void:
	for mi: MeshInstance3D in car.find_children("Body*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			var m := mi.get_surface_override_material(s) as ShaderMaterial
			if m and m.shader.resource_path.ends_with("car_paint.gdshader"):
				if not m.has_meta("own"): # this car only, not every car of its kind
					m = m.duplicate()
					m.set_meta("own", true)
					mi.set_surface_override_material(s, m)
				m.set_shader_parameter("paint", colour)
				if dirt >= 0.0: m.set_shader_parameter("dirt", dirt)

static func wheels(car: Node) -> Array[Node]:
	return car.find_children("Wheel_*", "MeshInstance3D", true, false)

static func roll(car: Node, metres: float) -> void:
	for w: MeshInstance3D in wheels(car):
		var r := maxf(w.mesh.get_aabb().size.y * 0.5, 0.05)
		var y := w.rotation.y
		w.rotation.y = 0.0
		w.rotation.x = wrapf(w.rotation.x + metres / r, -PI, PI)
		w.rotation.y = y

static func steer(car: Node, angle: float) -> void:
	for w: MeshInstance3D in wheels(car):
		if String(w.name).begins_with("Wheel_F"): w.rotation.y = angle

## Half the distance between the axles and half the width, read from the wheels.
static func base(car: Node) -> Vector2:
	var a := Vector3.ZERO
	for w: MeshInstance3D in wheels(car): a = a.max(w.position.abs())
	return Vector2(a.z, a.x)
