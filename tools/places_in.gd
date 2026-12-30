extends RefCounted
## More realistic places: a hospital, a supermarket, a prison, a petrol station, offices.
const LIST := ["place_hospital", "place_market", "place_prison", "place_petrol", "place_office"]

func _tubes(k: Object, xs: Array, zs: Array, h: float, color := "#eef4ff", power := 1.4, reach := 7.0, each := 1) -> void:
	var n := 0
	for x: float in xs:
		for z: float in zs:
			k.hang("light_tube", x, h - 0.08, z, 0, 1.6)
			k.box("lamp_white", Vector3(x, h - 0.07, z), Vector3(1.35, 0.03, 0.09), 0.0, false, "y", "Ceiling")
			if n % each == 0: k.light(x, h - 0.6, z, color, power, reach)
			n += 1

func _door(k: Object, x: float, z: float, turn: float, m := "laminate", open := 0.0, w := 1.0) -> void:
	# a leaf that hangs on its left edge
	var b := Basis(Vector3.UP, deg_to_rad(turn + open))
	var hinge := Vector3(x, 0, z) + Basis(Vector3.UP, deg_to_rad(turn)) * Vector3(-w * 0.5, 0, 0)
	k.box(m, hinge + b * Vector3(w * 0.5, 1.05, 0), Vector3(w - 0.03, 2.08, 0.045), turn + open)
	k.box("steel", hinge + b * Vector3(w - 0.12, 1.02, 0.05), Vector3(0.12, 0.025, 0.05), turn + open, false)
	k.box("steel", hinge + b * Vector3(w - 0.12, 1.02, -0.05), Vector3(0.12, 0.025, 0.05), turn + open, false)

func _sick_bed(k: Object, x: float, z: float, turn: float, messy := false) -> void:
	var b := Basis(Vector3.UP, deg_to_rad(turn))
	var at := func(p: Vector3) -> Vector3: return Vector3(x, 0, z) + b * p
	k.box("paint_white", at.call(Vector3(0, 0.45, 0)), Vector3(0.92, 0.07, 2.02), turn)
	k.box("cloth_cream", at.call(Vector3(0, 0.56, 0)), Vector3(0.88, 0.16, 1.96), turn, false)
	k.box("cloth_blue", at.call(Vector3(0.03 if messy else 0.0, 0.645, 0.32)), Vector3(0.96, 0.05, 1.2), turn + (7.0 if messy else 0.0), false)
	k.box("cloth_cream", at.call(Vector3(0, 0.68, -0.74)), Vector3(0.6, 0.11, 0.36), turn + (12.0 if messy else 0.0), false)
	for e: float in [-1.0, 1.0]:
		k.box("steel", at.call(Vector3(0, 0.72 if e < 0 else 0.62, e * 1.03)), Vector3(0.92, 0.5 if e < 0 else 0.34, 0.035), turn, false)
		for s: float in [-1.0, 1.0]:
			k.box("steel", at.call(Vector3(s * 0.4, 0.22, e * 0.88)), Vector3(0.045, 0.42, 0.045), turn, false)
			k.box("paint_black", at.call(Vector3(s * 0.4, 0.05, e * 0.88)), Vector3(0.05, 0.1, 0.1), turn, false)
			if e > 0:
				k.box("steel", at.call(Vector3(s * 0.48, 0.86, -0.15)), Vector3(0.025, 0.03, 0.9), turn, false)
				for q: float in [-0.55, -0.15, 0.25]:
					k.box("steel", at.call(Vector3(s * 0.48, 0.68, q)), Vector3(0.018, 0.34, 0.018), turn, false)
	# a pole for the drip
	k.box("steel", at.call(Vector3(0.68, 0.95, -0.8)), Vector3(0.022, 1.9, 0.022), turn, false)
	k.box("steel", at.call(Vector3(0.68, 1.88, -0.8)), Vector3(0.3, 0.018, 0.018), turn, false)
	k.box("cloth_cream", at.call(Vector3(0.79, 1.74, -0.8)), Vector3(0.12, 0.2, 0.03), turn, false)
	k.box("paint_black", at.call(Vector3(0.68, 0.03, -0.8)), Vector3(0.42, 0.04, 0.06), turn, false)
	k.box("paint_black", at.call(Vector3(0.68, 0.03, -0.8)), Vector3(0.06, 0.04, 0.42), turn, false)

# ---------------------------------------------------------------- a hospital floor, 30 x 15 m
func place_hospital(k: Object) -> void:
	var h := 2.9
	k.floor_("terrazzo", -15, -7.5, 15, 7.5)
	k.wall("wall_paint", -15, -7.5, 15, -7.5, h, [[2, 4, 0.95, 2.4], [6, 8, 0.95, 2.4], [12, 14, 0.95, 2.4], [16, 18, 0.95, 2.4], [22, 24, 0.95, 2.4], [26, 28, 0.95, 2.4]])
	k.wall("wall_paint", -15, 7.5, 15, 7.5, h, [[13.6, 16.4, 0, 2.4]])
	k.wall("wall_paint", -15, -7.5, -15, 7.5, h)
	k.wall("wall_paint", 15, -7.5, 15, 7.5, h, [[6.6, 8.6, 0, 2.3]])
	k.ceiling("stucco", -15.1, -7.6, 15.1, 7.6, h)
	# the corridor runs between z -1.2 and 1.4; wards behind, rooms in front
	k.wall("wall_paint", -15, -1.2, 15, -1.2, h, [[3.2, 4.5, 0, 2.15], [13.2, 14.5, 0, 2.15], [24.2, 25.5, 0, 2.15]], 0.14)
	k.wall("wall_paint", -15, 1.4, 15, 1.4, h, [[3.0, 4.1, 0, 2.15], [11.0, 19.0, 0, 2.6], [22.4, 23.5, 0, 2.15], [27.0, 28.1, 0, 2.15]], 0.14)
	for x: float in [-5.0, 5.0]:
		k.wall("wall_paint", x, -7.5, x, -1.2, h, [], 0.14)
	for x: float in [-4.0, 4.0, 10.0]:
		k.wall("wall_paint", x, 1.4, x, 7.5, h, [], 0.14)
	# a band along the walls and a rail for the hand
	for s: Array in [[-1.12, 1.0], [1.32, -1.0]]:
		for a: Array in ([[-15, -11.8], [-10.5, -1.8], [-0.5, 9.2], [10.5, 15]] if s[1] > 0 else [[-15, -12], [-10.9, -4], [4, 7.4], [8.5, 12], [13.1, 15]]):
			k.box("paint_green", Vector3((a[0] + a[1]) * 0.5, 0.45, s[0]), Vector3(a[1] - a[0], 0.9, 0.015), 0.0, false, "zZ")
			k.box("planks", Vector3((a[0] + a[1]) * 0.5, 0.95, s[0] + s[1] * 0.05), Vector3(a[1] - a[0], 0.11, 0.05), 0.0, false)
	# wards
	for w: float in [-10.0, 0.0, 10.0]:
		for i in 3:
			var x: float = w - 3.2 + i * 3.1
			_sick_bed(k, x, -6.3, 0, w == 0.0 and i == 1)
			k.put("cabinet_low", x + 1.25, -7.15, 0, 0.0, 0.62)
			if i < 2:
				k.box("steel", Vector3(x + 1.75, 2.2, -5.9), Vector3(0.025, 0.025, 3.0), 0.0, false)
				k.box("cloth_green", Vector3(x + 1.75, 1.25, -6.7 if i else -6.0), Vector3(0.05, 1.86, 1.2 if i else 2.7), 0.0, false)
	k.put("wheelchair", -2.6, -2.4, 140)
	k.put("wheelchair", 12.6, 0.6, 250)
	k.put("tool_cart", 8.0, -3.4, 80)
	k.put("trash_can", -13.9, -2.0, 0, 0.0, 0.8)
	k.put("trash_can", 4.4, -2.0, 0, 0.0, 0.8)
	k.put("chair_plastic", -8.8, -4.6, 200)
	k.put("chair_plastic", 11.4, -4.9, 160)
	# the hall: a desk, chairs to wait, plants
	k.box("laminate", Vector3(-2.2, 0.52, 3.5), Vector3(0.7, 1.04, 3.2))
	k.box("marble", Vector3(-2.2, 1.06, 3.5), Vector3(0.86, 0.05, 3.36), 0.0, false)
	k.put("laptop", -2.25, 3.1, 90, 1.085)
	k.put("school_chair", -3.2, 3.3, 90)
	k.put("drawers", -3.65, 5.4, 90)
	k.put("bench_wood", 3.5, 3.0, -90)
	k.put("bench_wood", 3.5, 4.4, -90)
	k.put("bench_wood", 3.5, 5.8, -90)
	k.put("plant_pot_big", -3.3, 6.9, 0)
	k.put("plant_pot_big", 3.3, 6.9, 40)
	k.put("wall_clock", 3.9, 3.6, -90, 2.2)
	k.put("picture_wide", -3.92, 3.4, 90, 1.6)
	k.box("paint_red", Vector3(0, 2.62, 1.52), Vector3(0.5, 0.16, 0.03), 0.0, false)
	k.box("paint_red", Vector3(0, 2.62, 1.52), Vector3(0.16, 0.44, 0.032), 0.0, false)
	# an operating room on the left, stores and a wash room on the right
	k.floor_("tiles_white", -14.9, 1.5, -4.1, 7.4, 0.012, 0.02)
	k.box("steel", Vector3(-10, 0.42, 4.7), Vector3(0.4, 0.84, 0.5))
	k.box("cloth_green", Vector3(-10, 0.92, 4.7), Vector3(0.62, 0.13, 2.0))
	k.hang("light_caged", -10, h - 0.75, 4.7)
	k.light(-10, 2.0, 4.7, "#ffffff", 2.2, 4.0)
	k.put("tool_cart", -11.7, 4.2, 90)
	k.put("storage_cart", -7.4, 6.6, 180, 0.0, 0.8)
	k.put("medkit", -11.7, 4.2, 20, 0.97)
	for x: float in [-14.4, -13.2]:
		k.put("cabinet_tall", x + 0.2, 7.0, 180, 0.0, 0.85)
	for z: float in [3.0, 4.6, 6.2]:
		k.put("rack_steel", 9.6, z, -90)
		k.put("box_cardboard", 9.6, z, 10, 0.92, 0.8)
		k.put("box_cardboard", 9.6, z + 0.1, 80, 1.42, 0.7)
	k.put("rack_wide", 6.6, 6.95, 180, 0.0, 0.95)
	k.put("medkit", 6.1, 6.9, 180, 1.0)
	k.put("medkit", 7.0, 6.9, 170, 1.0)
	k.floor_("tiles_bath", 10.1, 1.5, 14.9, 7.4, 0.012, 0.02)
	for x: float in [11.2, 12.6, 14.0]:
		k.box("paint_white", Vector3(x, 0.82, 7.15), Vector3(0.6, 0.16, 0.46))
		k.put("mirror", x, 7.36, 180, 1.3)
		k.box("steel", Vector3(x, 1.0, 7.28), Vector3(0.04, 0.2, 0.12), 0.0, false)
	for d: Array in [[-11.15, -1.2, 0, 82], [-1.15, -1.2, 0, 88], [9.85, -1.2, 0, 62], [-11.45, 1.4, 0, -84], [7.95, 1.4, 0, -80], [12.55, 1.4, 0, -70]]:
		_door(k, d[0], d[1], d[2], "paint_white", d[3], 1.2 if d[1] < 0 else 1.05)
	k.put("gate_iron", 15, 0.1, 90, 0.0, 0.68)
	k.put("extinguisher", -4.4, 1.28, 180)
	k.put("fire_alarm", 4.6, 1.3, 180, 1.4)
	k.put("sign_wet", -6.5, 0.2, 60)
	_tubes(k, [-12.5, -7.5, -2.5, 2.5, 7.5, 12.5], [0.1], h, "#e8f2ff", 1.3, 6.5)
	_tubes(k, [-12, -8, -2, 2, 8, 12], [-4.4], h, "#eef4ff", 1.3, 6.5, 2)
	_tubes(k, [-1.6, 1.6], [4.4], h, "#fff4e0", 1.3, 7.0, 2)
	_tubes(k, [-6.5, 7.0, 12.5], [4.4], h, "#eef4ff", 1.0, 6.0)
	k.spot("start", 0, 6.4, 0)
	for p: Array in [[-9.8, -3.6], [1.6, -3.4], [10, -3.4], [-12.8, 0.1], [-8.2, 3.4], [6.6, 4.4]]:
		k.spot("enemy", p[0], p[1])
	for p: Array in [[-11.7, 3.2], [6.5, 6.0], [13.8, -2.6], [-13.6, -3.0]]:
		k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- a supermarket, 26 x 18 m
func place_market(k: Object) -> void:
	var h := 3.8
	k.floor_("tiles_white", -13, -9, 13, 9)
	k.floor_("sidewalk", -13, 9, 13, 13)
	k.wall("wall_paint", -13, -9, 13, -9, h, [[3, 5, 0, 2.4]])
	k.wall("wall_paint", -13, -9, -13, 9, h)
	k.wall("wall_paint", 13, -9, 13, 9, h)
	k.wall("wall_paint", -13, 9, 13, 9, h, [[1, 5.6, 0.4, 2.9], [6.2, 10.8, 0.4, 2.9], [11.6, 14.4, 0, 2.6], [15.2, 19.8, 0.4, 2.9], [20.4, 25, 0.4, 2.9]])
	for x: float in [-9.7, -4.5, 4.5, 9.7]:
		k.box("glass_clear", Vector3(x, 1.65, 9), Vector3(4.6, 2.5, 0.03))
		k.box("paint_black", Vector3(x, 1.65, 9), Vector3(0.06, 2.5, 0.07), 0.0, false)
	k.box("paint_red", Vector3(0, 3.35, 9.16), Vector3(26, 0.7, 0.14), 0.0, false)
	k.box("paint_white", Vector3(0, 3.02, 9.17), Vector3(26, 0.08, 0.16), 0.0, false)
	k.ceiling("stucco", -13.1, -9.1, 13.1, 9.1, h)
	# rows of shelves, full of goods: boxes and tins in one mesh, real fruit in front
	var paints := ["paint_red", "paint_yellow", "paint_green", "paint_white", "cloth_blue", "cloth_ochre", "cloth_red", "laminate"]
	for r in 5:
		var x := -9.2 + r * 4.0
		for z0: float in [-6.4, -1.2]:
			k.box("paint_white", Vector3(x, 0.95, z0 + 2.2), Vector3(0.05, 1.9, 4.4))
			k.box("paint_white", Vector3(x, 0.08, z0 + 2.2), Vector3(1.0, 0.16, 4.4))
			for e: float in [0.0, 4.4]:
				k.box("paint_white", Vector3(x, 0.95, z0 + e), Vector3(1.0, 1.9, 0.04))
			for y: float in [0.62, 1.06, 1.5]:
				k.box("steel", Vector3(x, y, z0 + 2.2), Vector3(0.94, 0.025, 4.36), 0.0, false, "yYxX")
			for s: float in [-1.0, 1.0]:
				for y: float in [0.16, 0.635, 1.075, 1.515]:
					var z := z0 + 0.12
					while z < z0 + 4.2:
						var w: float = k.rng.randf_range(0.16, 0.34)
						var tall: float = k.rng.randf_range(0.17, 0.33)
						var m: String = paints[k.rng.randi() % paints.size()]
						var run: int = k.rng.randi_range(2, 4)
						for c in run:
							if z + w > z0 + 4.3: break
							if k.rng.randf() > 0.1:
								k.box(m, Vector3(x + s * k.rng.randf_range(0.27, 0.31), y + tall * 0.5, z + w * 0.5), Vector3(0.24, tall, w - 0.02), 0.0, false, "xXzZY")
							z += w
						z += 0.03
	# a heap of offers in the middle of the front
	for i in 4:
		for j in 4 - i:
			for q in 4 - i:
				k.put("box_cardboard", 5.4 + (j - (3 - i) * 0.5) * 0.56, 5.6 + (q - (3 - i) * 0.5) * 0.44, 90, 0.34 * i, 1.0)
	k.box("paint_yellow", Vector3(5.4, 1.95, 5.6), Vector3(0.9, 0.5, 0.03), 0.0, false)
	k.box("paint_red", Vector3(5.4, 1.95, 5.6), Vector3(0.7, 0.12, 0.05), 0.0, false)
	k.box("steel", Vector3(5.4, 1.55, 5.6), Vector3(0.03, 0.5, 0.03), 0.0, false)
	# fruit by the wall
	for i in 3:
		var z := -5.8 + i * 3.4
		k.box("planks", Vector3(11.9, 0.42, z), Vector3(1.5, 0.84, 2.8))
		for j in 3:
			k.put("crate_plastic", 11.55, z - 0.95 + j * 0.92, 90, 0.85, 1.35)
			k.put("crate_plastic", 12.2, z - 0.95 + j * 0.92, 90, 0.85, 1.35)
			k.heap(["apple", "lemon", "onion", "sweet_potato", "avocado", "lime", "pomegranate"][(i * 3 + j) % 7], 26, Vector3(11.55, 0.99, z - 0.95 + j * 0.92), 0.44, 0.58)
			k.heap(["pear", "onion", "lime", "apple", "pomegranate", "lemon", "avocado"][(i * 2 + j) % 7], 26, Vector3(12.2, 0.99, z - 0.95 + j * 0.92), 0.44, 0.58)
	# cold cabinets along the back
	for i in 5:
		var x := -11.6 + i * 2.3
		if i == 4: x = 0.2
		k.box("paint_white", Vector3(x, 1.05, -8.5), Vector3(2.2, 2.1, 0.7))
		k.box("glass_dark", Vector3(x, 1.15, -8.13), Vector3(2.0, 1.7, 0.03), 0.0, false)
		k.box("lamp_blue", Vector3(x, 2.03, -8.12), Vector3(2.0, 0.05, 0.03), 0.0, false)
		for s: float in [-0.08, 0.08]:
			k.box("steel", Vector3(x + s, 1.15, -8.09), Vector3(0.025, 0.6, 0.03), 0.0, false)
	_door(k, -9.0, -9.0, 0, "paint_white", 0.0, 2.0)
	# tills
	for i in 3:
		var x := -9.6 + i * 3.4
		k.box("laminate", Vector3(x, 0.45, 5.9), Vector3(0.7, 0.9, 2.4))
		k.box("paint_black", Vector3(x, 0.915, 5.5), Vector3(0.5, 0.03, 1.5), 0.0, false)
		k.put("cash_register", x, 6.75, 90, 0.9, 0.85)
		k.box("steel", Vector3(x - 0.3, 1.3, 4.8), Vector3(0.04, 2.6, 0.04), 0.0, false)
		k.box("lamp_green" if i < 2 else "lamp_red", Vector3(x - 0.3, 2.55, 4.8), Vector3(0.3, 0.22, 0.12), 0.0, false)
		k.put("school_chair", x + 0.85, 6.6, -90)
	k.put("trash_can", 1.4, 8.4, 180, 0.0, 0.8)
	for z: float in [4.6, 5.8, 7.0]:
		k.put("storage_cart", 11.6, z, 90, 0.0, 0.7)
	k.put("sign_wet", 1.2, 1.4, 30)
	k.put("camera_security", 12.7, -8.6, -40, 3.2)
	k.put("extinguisher", 12.85, 2.9, -90)
	k.put("bench_street", 5, 11.4, 180)
	k.put("trash_can", 7.4, 11.3, 180)
	k.put("planter_long", -6, 11.6, 0)
	for x: float in [-7.2, -3.2, 0.8, 4.8, 9.2]:
		k.box("lamp_white", Vector3(x, h - 0.05, 0), Vector3(0.12, 0.05, 15), 0.0, false, "yxXzZ", "Ceiling")
		for z: float in [-5.0, 1.0, 6.4]:
			k.light(x, h - 0.7, z, "#f6f9ff", 1.25, 7.0)
	k.light(11, h - 0.8, -2.5, "#fff0d0", 1.5, 6.5)
	k.spot("start", 0, 10.6, 0)
	for p: Array in [[-11.3, -3], [-7.1, -5], [-2.9, 2.2], [0.8, -5.5], [4.8, -1], [9.6, 2.4]]:
		k.spot("enemy", p[0], p[1])
	for p: Array in [[-7.2, 1.4], [4.8, -7.2], [-11.8, 2.5], [9.4, -7.4]]:
		k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- a prison block, 28 x 13 m, two floors of cells
func place_prison(k: Object) -> void:
	var h := 6.2
	k.floor_("concrete_worn", -14, -6.5, 14, 6.5)
	for z: float in [-6.5, 6.5]:
		k.wall("concrete", -14, z, 14, z, h)
	k.wall("concrete", -14, -6.5, -14, 6.5, h, [[5.2, 7.8, 0, 2.6], [5.7, 7.3, 4.0, 5.4]])
	k.wall("concrete", 14, -6.5, 14, 6.5, h, [[5.0, 8.0, 0, 2.9], [5.7, 7.3, 4.0, 5.4]])
	k.ceiling("concrete", -14.1, -6.6, 14.1, 6.6, h)
	for s: float in [-1.0, 1.0]:
		k.box("concrete", Vector3(0, 2.9, s * 4.95), Vector3(28, 0.2, 3.1)) # the floor above
		k.box("concrete", Vector3(0, 2.9, s * 2.85), Vector3(28, 0.16, 1.1)) # the walk in front of it
		_rail(k, -11.6, s * 2.34, 14 if s < 0 else 9.6, s * 2.34, 3.0)
		for i in 8:
			var x := -14 + i * 3.5
			for y: float in [0.0, 3.0]:
				if i > 0: k.box("concrete", Vector3(x, y + 1.4, s * 4.95), Vector3(0.18, 2.8, 3.1))
				var open: bool = (i * 5 + int(y) + int(s)) % 4 == 0
				k.box("concrete", Vector3(x + 0.35, y + 1.4, s * 3.4), Vector3(0.7, 2.8, 0.14))
				k.box("concrete", Vector3(x + 3.3, y + 1.4, s * 3.4), Vector3(0.4, 2.8, 0.14))
				k.box("concrete", Vector3(x + 1.9, y + 2.5, s * 3.4), Vector3(2.4, 0.6, 0.14))
				_bars_y(k, x + 0.7, s * 3.4, x + 2.0, y, 2.2)
				if not open: _bars_y(k, x + 2.0, s * 3.4, x + 3.1, y, 2.2)
				# a bed on the wall, a wash bowl, a stool
				k.box("steel", Vector3(x + 0.6, y + 0.5, s * 5.2), Vector3(0.8, 0.06, 2.0))
				k.box("cloth_ochre", Vector3(x + 0.6, y + 0.58, s * 5.2), Vector3(0.76, 0.1, 1.94), 0.0, false)
				k.box("cloth_cream", Vector3(x + 0.6, y + 0.67, s * 6.0), Vector3(0.5, 0.09, 0.32), 0.0, false)
				k.box("steel", Vector3(x + 0.6, y + 1.55, s * 5.2), Vector3(0.8, 0.06, 2.0), 0.0, false)
				k.box("cloth_ochre", Vector3(x + 0.6, y + 1.63, s * 5.2), Vector3(0.76, 0.1, 1.94), 0.0, false)
				k.box("steel", Vector3(x + 2.9, y + 0.45, s * 6.1), Vector3(0.42, 0.42, 0.55), 0.0, y == 0.0)
				k.box("steel", Vector3(x + 2.1, y + 0.85, s * 6.27), Vector3(0.45, 0.14, 0.36), 0.0, false)
				k.box("lamp_warm", Vector3(x + 1.8, y + 2.72, s * 5.0), Vector3(0.5, 0.03, 0.12), 0.0, false, "y")
	k.box("concrete", Vector3(-12.8, 2.9, 0), Vector3(2.4, 0.16, 4.7)) # from one side to the other
	_rail_x(k, -11.6, -2.34, 2.34, 3.0)
	for z: float in [-1.6, 0.0, 1.6]: k.box("steel", Vector3(-11.6, 3.5, z), Vector3(0.045, 1.1, 0.045), 0.0, false)
	# stairs at the far end, up to the walk
	var steps := 16
	for i in steps:
		k.box("metal_plate", Vector3(5.0 + (i + 0.5) * 0.29, (i + 1) * 3.0 / steps - 0.03, 1.72), Vector3(0.31, 0.06, 1.15), 0.0, false)
	_slope(k, Vector3(5.0, 0, 1.72), Vector3(9.64, 3.0, 1.72), 1.15)
	k.box("metal_plate", Vector3(10.2, 2.95, 1.75), Vector3(1.15, 0.1, 1.2))
	_rail(k, 9.65, 1.15, 10.8, 1.15, 3.0)
	_rail_x(k, 10.8, 1.15, 2.34, 3.0)
	k.put("gate_iron", 14, 0, 90)
	_door(k, -14, 0, 90, "paint_green", 60, 2.4)
	# the yard inside
	for x: float in [-7.5, -2.5]:
		k.put("table_round", x, 0, 0, 0.0, 0.95)
		for a in 4:
			k.put("stool_folding", x + sin(a * PI / 2 + 0.7) * 1.15, cos(a * PI / 2 + 0.7) * 1.15, a * 90)
	k.put("trash_can_rust", -12.9, -1.9, 0)
	k.put("camera_security", -13.8, 2.1, 60, 5.2)
	k.put("camera_security", 13.8, -2.1, 240, 5.2)
	k.put("tyre", 2.3, -1.7, 30)
	k.put("crate_open", 12.6, -1.6, 15)
	k.put("payphone", -13.7, -2.0, 90)
	for x: float in [-11.0, -5.5, 0.0, 5.5, 11.0]:
		k.hang("light_caged", x, h - 0.75, 0)
		k.box("lamp_white", Vector3(x, h - 0.72, 0), Vector3(0.9, 0.03, 0.2), 0.0, false, "y", "Ceiling")
		k.light(x, h - 1.3, 0, "#dfe9ff", 2.4, 9.5, x == 0.0)
	for x: float in [-10.5, -3.5, 3.5, 10.5]:
		for s: float in [-1.0, 1.0]:
			k.light(x, 2.2, s * 4.6, "#ffdca8", 0.7, 4.6)
	k.spot("start", -12.4, 0, 270)
	for p: Array in [[-5, 1.8], [0.5, 0], [3.8, -1.2], [9.5, -1.0], [12.2, 0.8]]:
		k.spot("enemy", p[0], p[1])
	k.spot("enemy", -3, -2.8, 0, 3.02)
	for p: Array in [[8.0, -1.4], [-2.5, 1.7]]:
		k.spot("item", p[0], p[1])
	k.spot("item", 12.5, 2.8, 0, 3.02)

func _bars_y(k: Object, x0: float, z: float, x1: float, y: float, high: float) -> void:
	for i in int((x1 - x0) / 0.13) + 1:
		k.box("steel", Vector3(x0 + i * 0.13, y + high * 0.5, z), Vector3(0.024, high, 0.024), 0.0, false, "xXzZ")
	for q: float in [0.05, 1.1, high - 0.05]:
		k.box("steel", Vector3((x0 + x1) * 0.5, y + q, z), Vector3(x1 - x0, 0.06, 0.05))

func _rail(k: Object, x0: float, z: float, x1: float, _z1: float, y: float) -> void:
	for q: float in [0.55, 1.05]:
		k.box("steel", Vector3((x0 + x1) * 0.5, y + q, z), Vector3(absf(x1 - x0), 0.045, 0.045))
	for i in int(absf(x1 - x0) / 1.4) + 1:
		k.box("steel", Vector3(x0 + i * 1.4, y + 0.5, z), Vector3(0.045, 1.1, 0.045), 0.0, false)

func _rail_x(k: Object, x: float, z0: float, z1: float, y: float) -> void:
	for q: float in [0.55, 1.05]:
		k.box("steel", Vector3(x, y + q, (z0 + z1) * 0.5), Vector3(0.045, 0.045, absf(z1 - z0)))

## The body of a stair: a thick board under the steps, turned to their slope.
func _slope(k: Object, a: Vector3, b: Vector3, wide: float) -> void:
	var c := CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	var d := b - a
	(c.shape as BoxShape3D).size = Vector3(d.length() + 0.1, 0.12, wide)
	c.position = (a + b) * 0.5 + Vector3.DOWN * 0.05
	c.rotation.z = atan2(d.y, d.x)
	c.name = "Stair"
	k._own(k.body, c)
	for s: float in [-1.0, 1.0]:
		var side := CollisionShape3D.new() # nobody steps off, or on, over the rail
		side.shape = BoxShape3D.new()
		(side.shape as BoxShape3D).size = Vector3(d.length() * 0.8, 1.0, 0.05)
		side.position = a.lerp(b, 0.6) + Vector3(0, 0.5, s * wide * 0.5)
		side.rotation.z = atan2(d.y, d.x)
		k._own(k.body, side)
		var n := 8
		for i in n:
			var p := a.lerp(b, (i + 0.5) / n)
			k.box("steel", Vector3(p.x, p.y + 0.5, a.z + s * wide * 0.5), Vector3(0.04, 1.0, 0.04), 0.0, false)
			k.box("steel", Vector3(p.x, p.y + 1.0, a.z + s * wide * 0.5), Vector3(absf(d.x) / n, 0.05, 0.05), 0.0, false)

# ---------------------------------------------------------------- a petrol station by the road, 44 x 32 m
func place_petrol(k: Object) -> void:
	k.floor_("asphalt", -22, -16, 22, 8)
	k.floor_("road_worn", -22, 9.4, 22, 16, -0.06)
	k.floor_("sidewalk", -22, 8, -10, 9.4, 0.06)
	k.floor_("sidewalk", -2, 8, 4, 9.4, 0.06)
	k.floor_("sidewalk", 12, 8, 22, 9.4, 0.06)
	k.floor_("asphalt", -10, 8, -2, 9.4, -0.02)
	k.floor_("asphalt", 4, 8, 12, 9.4, -0.02)
	for x in 11:
		k.box("paint_white", Vector3(-20 + x * 4, -0.053, 12.7), Vector3(1.8, 0.015, 0.13), 0.0, false, "Y")
	# the roof over the pumps
	for x: float in [-6.5, 6.5]:
		k.box("paint_white", Vector3(x, 2.35, -1), Vector3(0.42, 4.7, 0.42))
		k.box("paint_red", Vector3(x, 0.5, -1), Vector3(0.46, 1.0, 0.46), 0.0, false)
	k.box("paint_white", Vector3(0, 5.0, -1), Vector3(19, 0.6, 9.4))
	k.box("paint_red", Vector3(0, 5.05, -1), Vector3(19.1, 0.34, 9.5), 0.0, false, "xXzZ")
	for x: float in [-6, 0, 6]:
		for z: float in [-3, 1]:
			k.box("lamp_white", Vector3(x, 4.69, z), Vector3(1.1, 0.03, 0.5), 0.0, false, "y")
	for x: float in [-6, 6]:
		k.light(x, 4.2, -1, "#f4f8ff", 2.6, 10.0)
	# four pumps on two islands
	for x: float in [-3.6, 3.6]:
		k.box("concrete", Vector3(x, 0.08, -1), Vector3(1.3, 0.16, 6.4))
		for z: float in [-3.0, 1.0]:
			k.box("paint_white", Vector3(x, 0.96, z), Vector3(0.55, 1.6, 0.95))
			k.box("paint_red", Vector3(x, 1.82, z), Vector3(0.6, 0.22, 1.0), 0.0, false)
			for s: float in [-1.0, 1.0]:
				k.box("paint_black", Vector3(x + s * 0.28, 1.42, z), Vector3(0.02, 0.32, 0.6), 0.0, false)
				k.box("lamp_green", Vector3(x + s * 0.292, 1.45, z), Vector3(0.01, 0.09, 0.34), 0.0, false)
				k.box("paint_black", Vector3(x + s * 0.31, 0.95, z - 0.3), Vector3(0.07, 0.3, 0.09), 0.0, false)
				k.box("paint_black", Vector3(x + s * 0.33, 0.62, z - 0.3), Vector3(0.035, 0.5, 0.035), 0.0, false)
				k.box("paint_black", Vector3(x + s * 0.33, 0.62, z + 0.1), Vector3(0.035, 0.6, 0.035), 0.0, false)
				k.box("paint_black", Vector3(x + s * 0.33, 0.36, z - 0.1), Vector3(0.035, 0.035, 0.43), 0.0, false)
		k.put("trash_can", x, -1.0, 90, 0.16, 0.85)
		for z: float in [-4.5, 2.5]:
			k.box("paint_yellow", Vector3(x, 0.55, z), Vector3(0.14, 0.95, 0.14))
	# the shop
	var h := 3.4
	k.floor_("tiles_white", -9, -15, 7, -8, 0.03, 0.1)
	k.wall("wall_paint", -9, -15, 7, -15, h, [], 0.22)
	k.wall("wall_paint", -9, -15, -9, -8, h, [], 0.22)
	k.wall("wall_paint", 7, -15, 7, -8, h, [], 0.22)
	k.wall("wall_paint", -9, -8, 7, -8, h, [[0.8, 5.8, 0.5, 2.7], [6.9, 9.1, 0, 2.5], [10.2, 15.2, 0.5, 2.7]], 0.22)
	k.ceiling("wall_paint", -9.3, -15.3, 7.3, -7.7, h)
	k.box("paint_red", Vector3(-1, 3.1, -7.8), Vector3(16.4, 0.6, 0.2), 0.0, false)
	for x: float in [-5.7, 3.7]:
		k.box("glass_clear", Vector3(x, 1.6, -8), Vector3(5, 2.2, 0.03))
		k.box("paint_black", Vector3(x, 1.6, -8), Vector3(0.06, 2.2, 0.08), 0.0, false)
	k.box("laminate", Vector3(4.6, 0.5, -12.2), Vector3(0.7, 1.0, 3.2))
	k.put("cash_register", 4.6, -12.6, 90, 1.0, 0.85)
	k.put("rack_wide", 6.5, -12.2, -90, 0.03, 0.9)
	var paints := ["paint_red", "paint_yellow", "paint_green", "cloth_blue", "cloth_ochre", "laminate", "paint_white"]
	for x: float in [-6.4, -3.2, 0.0]:
		k.box("paint_white", Vector3(x, 0.75, -12), Vector3(0.9, 0.05, 3.4), 0.0, false)
		k.box("paint_white", Vector3(x, 0.72, -12), Vector3(0.06, 1.44, 3.4))
		k.box("paint_white", Vector3(x, 0.18, -12), Vector3(0.9, 0.3, 3.4))
		for s: float in [-1.0, 1.0]:
			for y: float in [0.33, 0.775]:
				var z := -13.6
				while z < -10.5:
					var w: float = k.rng.randf_range(0.18, 0.32)
					var t: float = k.rng.randf_range(0.18, 0.34)
					if k.rng.randf() > 0.18: k.box(paints[k.rng.randi() % paints.size()], Vector3(x + s * 0.25, y + t * 0.5, z + w * 0.5), Vector3(0.26, t, w - 0.02), 0.0, false, "xXzZY")
					z += w
	for x: float in [-7.6, -5.4, -3.2, -1.0]:
		k.box("paint_white", Vector3(x, 1.05, -14.5), Vector3(2.1, 2.1, 0.7))
		k.box("glass_dark", Vector3(x, 1.15, -14.13), Vector3(1.9, 1.7, 0.03), 0.0, false)
		k.box("lamp_blue", Vector3(x, 2.03, -14.12), Vector3(1.9, 0.05, 0.03), 0.0, false)
	k.put("coffee_table", -7.9, -9.2, 0, 0.03, 0.7)
	_tubes(k, [-5.5, 0.0, 4.6], [-11.6], h, "#f2f7ff", 1.5, 7.0)
	# around it
	k.put("car_sedan", 1.55, -2.6, 180)
	k.put("car_hatch", -5.7, 0.6, 0)
	k.put("car_van", 12.4, -6.2, 78)
	k.put("car_pickup_wreck", -17.2, -7.6, 32)
	k.put("propane", 8.2, -9.2, 0)
	k.put("propane", 8.6, -9.5, 30)
	k.put("propane", 8.7, -9.0, 80)
	k.put("tyre", 9.6, -14.2, 20)
	k.put("tyre", 9.6, -14.2, 70, 0.18)
	k.put("barrel_steel", 11.2, -14.6, 0)
	k.put("barrel_blue", 11.9, -14.2, 0)
	k.put("jerrycan", 4.4, -0.4, 40, 0.16)
	k.put("generator", 10.4, -11.0, 90)
	k.put("trash_bag", -10.2, -13.8, 0)
	k.put("trash_bag", -10.9, -13.3, 80)
	k.put("aircon", 7.25, -10.2, 90, 1.9)
	k.put("utility_box", 14.0, -14.9, 0)
	k.put("payphone", -9.6, -9.0, 180)
	k.put("bench_street", -11.9, -8.6, 0)
	k.put("hydrant", 13.2, 8.7, 0, 0.06)
	for x: float in [-14.5, 15.5]:
		k.put("street_lamp", x, 7.4, 180)
		k.light(x, 5.4, 8.0, "#ffd9a0", 2.2, 11.0)
	# the tall sign with prices
	k.box("paint_white", Vector3(17.5, 3.4, 6.2), Vector3(0.3, 6.8, 0.3))
	k.box("paint_red", Vector3(17.5, 6.6, 6.2), Vector3(2.4, 1.3, 0.35), 0.0, false)
	for i in 3:
		k.box("paint_black", Vector3(17.5, 5.55 - i * 0.62, 6.2), Vector3(2.2, 0.52, 0.3), 0.0, false)
		k.box("lamp_green" if i else "lamp_red", Vector3(17.9, 5.55 - i * 0.62, 6.2), Vector3(0.9, 0.24, 0.33), 0.0, false, "zZ")
	for x in 23:
		if x != 22: k.put("fence_link", -21 + x * 1.91, -15.9, 0)
	for z in 11:
		k.put("fence_link", -21.95, -14.9 + z * 1.91, 90)
		k.put("fence_link", 21.95, -14.9 + z * 1.91, 90)
	for p: Array in [[-16, -11], [16, -8], [-18, 2], [19, -2]]:
		k.put("planter", p[0], p[1], 0)
	k.spot("start", 7.5, 6.5, 0)
	for p: Array in [[-13, -5], [-3, -10], [2, -9.6], [13, -9], [0, 4], [-15, 5]]:
		k.spot("enemy", p[0], p[1])
	for p: Array in [[-1.6, -12.4], [11.0, -12.6], [-17, -13], [5.6, -13.6]]:
		k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- offices, 22 x 14 m
func place_office(k: Object) -> void:
	var h := 2.95
	k.floor_("carpet", -11, -7, 11, 7)
	k.wall("wall_paint", -11, -7, 11, -7, h, [[1, 6.6, 0.8, 2.6], [7.6, 13.2, 0.8, 2.6], [14.2, 21, 0.8, 2.6]])
	k.wall("wall_paint", -11, 7, 11, 7, h, [[3.0, 5.0, 0, 2.3]])
	k.wall("wall_paint", -11, -7, -11, 7, h)
	k.wall("wall_paint", 11, -7, 11, 7, h)
	k.ceiling("wall_paint", -11.1, -7.1, 11.1, 7.1, h)
	for w: Array in [[-7.2, 5.6], [-0.6, 5.6], [6.6, 6.8]]:
		k.box("glass_clear", Vector3(w[0], 1.7, -7), Vector3(w[1], 1.8, 0.03))
		for e in 4:
			k.box("paint_black", Vector3(w[0] - w[1] * 0.5 + w[1] * e / 3.0, 1.7, -7), Vector3(0.06, 1.8, 0.08), 0.0, false)
	# glass rooms on the right: a meeting room and the boss
	k.box("paint_white", Vector3(5.5, 2.75, -1), Vector3(0.12, 0.4, 12), 0.0, false)
	for z: Array in [[-6.9, -3.0], [-1.9, 3.0], [4.1, 7.0]]:
		k.box("glass_clear", Vector3(5.5, 1.28, (z[0] + z[1]) * 0.5), Vector3(0.03, 2.55, z[1] - z[0]))
		k.box("paint_black", Vector3(5.5, 0.04, (z[0] + z[1]) * 0.5), Vector3(0.08, 0.08, z[1] - z[0]), 0.0, false)
		for q: float in z:
			k.box("paint_black", Vector3(5.5, 1.28, q), Vector3(0.07, 2.55, 0.06), 0.0, false)
	k.wall("wall_paint", 5.5, 1.0, 11, 1.0, h, [], 0.12)
	k.put("dining_table", 8.3, -3.2, 90, 0.0, 1.15)
	for z: float in [-4.4, -3.2, -2.0]:
		k.put("dining_chair", 7.1, z, 90)
		k.put("dining_chair", 9.5, z, -90)
	k.put("laptop", 8.0, -3.6, 90, 0.92)
	k.box("paint_black", Vector3(10.9, 1.6, -3.2), Vector3(0.05, 1.0, 1.8), 0.0, false)
	k.put("office_desk", 8.4, 3.6, 0)
	k.put("armchair", 8.4, 4.9, 180, 0.0, 0.9)
	k.put("laptop", 8.4, 3.7, 180, 0.79)
	k.put("desk_lamp", 9.2, 3.5, 200, 0.79)
	k.put("bookshelf", 10.6, 5.6, -90)
	k.put("picture_wide", 10.88, 3.3, -90, 1.6)
	k.put("sofa_leather", 7.6, 1.55, 0, 0.0, 0.9)
	# desks back to back, with low screens between them
	for i in 3:
		for j in 2:
			var x := -8.6 + i * 4.4
			var z := -4.2 + j * 5.2
			for s: float in [-1.0, 1.0]:
				k.put("office_desk", x, z + s * 0.52, 0 if s > 0 else 180)
				k.put("school_chair", x + k.rng.randf_range(-0.2, 0.2), z + s * 1.35, (180 if s > 0 else 0) + k.rng.randf_range(-30, 30))
				if k.rng.randf() < 0.85: k.put("laptop", x + k.rng.randf_range(-0.3, 0.3), z + s * 0.55, 180 if s > 0 else 0, 0.79)
				if k.rng.randf() < 0.5: k.put("books", x + 0.65, z + s * 0.5, k.rng.randf_range(0, 360), 0.79)
				elif k.rng.randf() < 0.5: k.put("tea_cup", x - 0.7, z + s * 0.5, 40, 0.79)
				if k.rng.randf() < 0.4: k.put("desk_lamp", x + 0.78, z + s * 0.3, 180 if s > 0 else 0, 0.79)
			k.box("cloth_blue", Vector3(x, 1.0, z), Vector3(2.0, 0.45, 0.035), 0.0, false)
	k.put("drawers", -10.6, -1.5, 90)
	k.put("cabinet_low", -10.6, 0.2, 90)
	k.put("cabinet_tall", -10.55, 6.3, 90, 0.0, 0.9)
	k.put("coffee_cart", 3.0, 6.3, 180, 0.0, 0.8)
	k.put("microwave", -4.2, 6.55, 180, 0.95)
	k.box("laminate", Vector3(-4.4, 0.46, 6.55), Vector3(2.2, 0.92, 0.65))
	k.box("marble", Vector3(-4.4, 0.935, 6.55), Vector3(2.26, 0.03, 0.7), 0.0, false)
	k.put("kettle", -4.9, 6.55, 30, 0.95)
	k.put("plant_pot_big", 4.8, -6.3, 0)
	k.put("plant_pot_big", -10.3, -6.3, 90)
	k.put("plant_pot_big", 0.6, 6.4, 30)
	k.put("plant_small", 6.1, 6.4, 0)
	k.put("trash_can", -2.0, 6.5, 180, 0.0, 0.7)
	k.put("wall_clock", 2.6, 6.88, 180, 2.2)
	k.put("extinguisher", -5.6, 6.88, 180)
	k.put("camera_security", 4.9, 6.7, 200, 2.5)
	k.put("box_cardboard", -9.9, 3.6, 20)
	k.put("box_cardboard", -10.2, 4.1, 80)
	_tubes(k, [-8.6, -4.2, 0.2, 3.9], [-4.2, 1.0, 5.0], h, "#f4f7ff", 1.1, 6.0, 2)
	_tubes(k, [8.3], [-3.2, 4.0], h, "#fff1da", 1.4, 6.0)
	k.spot("start", -7.0, 5.9, 0)
	for p: Array in [[-6.4, -1.6], [-2.0, -6.0], [2.6, -1.6], [6.4, -0.4], [7.0, 5.6]]:
		k.spot("enemy", p[0], p[1])
	for p: Array in [[-10.0, -4.6], [10.2, -6.2], [3.9, 3.4], [9.9, 2.0]]:
		k.spot("item", p[0], p[1])
