extends RefCounted
## Open nature: ground with hills, trees, rocks and plants of the realistic library.
const LIST := ["place_forest", "place_canyon", "place_beach", "place_country", "place_snowpass"]

var no := FastNoiseLite.new()

func _wave(s: int, f: float) -> void:
	no.seed = s
	no.frequency = f
	no.fractal_octaves = 3

func _near(line: Array, x: float, z: float) -> float:
	var d := INF
	for i in line.size() - 1:
		var q := Geometry2D.get_closest_point_to_segment(Vector2(x, z), line[i], line[i + 1])
		d = minf(d, q.distance_to(Vector2(x, z)))
	return d

func _smooth(p: Array) -> Array:
	var c := Curve2D.new()
	for i in p.size():
		var t: Vector2 = (p[mini(i + 1, p.size() - 1)] - p[maxi(i - 1, 0)]) * 0.18
		c.add_point(p[i], -t, t)
	return Array(c.tessellate(3, 6))

# ---------------------------------------------------------------- a forest with a path, a clearing and a camp
func place_forest(k: Object) -> void:
	_wave(4, 0.022)
	var way := _smooth([Vector2(-2, 40), Vector2(4, 26), Vector2(-5, 14), Vector2(0, 2), Vector2(10, -10), Vector2(4, -24), Vector2(-4, -40)])
	var side := _smooth([Vector2(0, 2), Vector2(-14, -2), Vector2(-26, -10)])
	var high := func(x: float, z: float) -> float:
		var d := minf(_near(way, x, z), _near(side, x, z))
		var flat := smoothstep(1.5, 12.0, d) * smoothstep(5.0, 12.0, Vector2(x, z - 1.0).length()) * smoothstep(5.0, 13.0, Vector2(x + 26, z + 10).length())
		return no.get_noise_2d(x, z) * 7.0 * flat + smoothstep(24.0, 44.0, maxf(absf(x), absf(z) * 0.86)) * 3.2 * flat + no.get_noise_2d(x * 6.0, z * 6.0) * 0.16
	var mark := func(x: float, z: float) -> Color:
		var d := minf(_near(way, x, z), _near(side, x, z) + 0.3)
		return Color(clampf(1.0 - (d - 0.6) / 1.3, 0.0, 1.0), 0, 0)
	k.terrain("terrain_forest", -44, -44, 44, 44, high, mark)
	var free := func(x: float, z: float) -> bool:
		return minf(_near(way, x, z), _near(side, x, z)) > 2.6 and Vector2(x, z - 1.0).length() > 8.5 and Vector2(x + 26, z + 10).length() > 7.5
	k.throw(["tree_fir", "tree_fir_tall"], 120, -43, -43, 43, 43, 3.6, free, 0.8, 1.35, 0.15)
	k.throw(["moss_rock_flat", "moss_rock_tall", "moss_rock_small", "rocks_moss", "rock_block"], 26, -40, -40, 40, 40, 4.0, free, 0.7, 1.3, 0.25)
	k.throw(["stump", "stump_old", "log", "branches"], 22, -36, -36, 36, 36, 4.0, free, 0.9, 1.3, 0.05)
	var by := func(x: float, z: float) -> bool: return minf(_near(way, x, z), _near(side, x, z)) > 1.3
	k.sow("fern", 900, -42, -42, 42, 42, by, 0.8, 1.7, 40.0)
	k.sow("fern_small", 700, -42, -42, 42, 42, by, 0.8, 1.8, 30.0)
	k.sow("grass_blades", 9000, -42, -42, 42, 42, by, 0.7, 1.5, 30.0, Color("#8fae6c"), Color("#c0bd84"))
	k.sow("dandelion", 160, -30, -30, 30, 30, func(x: float, z: float) -> bool: return _near(way, x, z) < 4.0 and _near(way, x, z) > 1.4, 0.8, 1.4, 24.0)
	# the camp
	k.on("fire_pit", -26, -10, 0, 1.0, 0.03)
	k.light(-26, k.y_at(-26, -10) + 0.6, -10, "#ff9a45", 2.0, 9.0)
	for p: Array in [["log_big", -28.8, -9.0, 70], ["log", -24.6, -13.0, 10], ["crate_military", -30.0, -13.4, 20], ["jerrycan", -29.0, -14.2, 0], ["lantern_wood", -23.6, -8.2, 0], ["ammo_box", -30.2, -12.2, 80], ["axe_wood", -24.0, -12.2, 40], ["suitcase", -22.4, -12.8, 100]]:
		if k.paths.has(p[0]): k.on(p[0], p[1], p[2], p[3])
	var y: float = k.y_at(-27, -15)
	for e: Array in [[-29.0, -16.6], [-25.0, -16.6], [-29.0, -14.0], [-25.0, -14.0]]: k.box("planks", Vector3(e[0], k.y_at(e[0], e[1]) + 1.05, e[1]), Vector3(0.09, 2.3, 0.09))
	k.cloth("cloth_green", Vector3(-27, y + 2.15, -15.3), 4.4, 3.2, 0.3, 0.5, 0)
	k.on("log_big", 2.4, 30.4, 100, 1.1, 0.05)
	k.spot("start", 0.6, 36, 0)
	for p: Array in [[-4, 14], [8, -8], [-20, -7], [3, -22], [1, 1]]: k.spot("enemy", p[0], p[1])
	for p: Array in [[-27, -12.4], [16, 8], [-3, -34]]: k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- a canyon in the desert
func place_canyon(k: Object) -> void:
	_wave(9, 0.02)
	var way := _smooth([Vector2(-50, 6), Vector2(-30, -2), Vector2(-10, 5), Vector2(10, -4), Vector2(30, 3), Vector2(50, -2)])
	var high := func(x: float, z: float) -> float:
		var d := _near(way, x, z)
		return smoothstep(11.0, 23.0, d) * (9.0 + no.get_noise_2d(x, z) * 5.0) + no.get_noise_2d(x * 2.0, z * 2.0) * 0.9 * smoothstep(1.0, 6.0, d) + no.get_noise_2d(x * 7.0, z * 7.0) * 0.12
	var mark := func(x: float, z: float) -> Color: return Color(clampf(1.0 - (_near(way, x, z) - 1.6) / 2.6, 0.0, 1.0), 0, 0)
	k.terrain("terrain_desert", -52, -34, 52, 34, high, mark)
	var i := 0
	for c: Array in [[-38, 0], [-20, 0], [-1, 0], [17, 0], [36, 0], [-42, 1], [-23, 1], [-4, 1], [15, 1], [34, 1]]:
		var wz := 0.0
		for q in 200: # where the way is at this x
			if absf(_near(way, c[0], -10.0 + q * 0.1)) < 0.12: wz = -10.0 + q * 0.1
		k.put("cliff_long", c[0], wz + (15.5 if c[1] else -15.5), (180 if c[1] else 0) + sin(i * 2.4) * 9.0, -1.0, 1.12 + 0.12 * sin(i * 1.7))
		i += 1
	var side := func(x: float, z: float) -> bool: return _near(way, x, z) > 3.4 and _near(way, x, z) < 10.5
	k.throw(["boulder_big", "boulder_long", "boulder_flat", "boulder"], 34, -48, -26, 48, 26, 3.4, side, 0.7, 1.5, 0.2)
	k.throw(["tree_quiver", "tree_quiver_small", "tree_quiver"], 26, -48, -26, 48, 26, 4.0, side, 0.8, 1.5, 0.05)
	k.sow("gazania", 420, -50, -28, 50, 28, func(x: float, z: float) -> bool: return _near(way, x, z) > 2.4 and _near(way, x, z) < 13.0, 0.9, 1.9, 34.0)
	k.sow("heath", 160, -50, -28, 50, 28, side, 0.8, 1.6, 34.0)
	k.on("fort_wall_broken", 24, -7.4, 80, 1.0, 0.3)
	k.on("barrel_broken", 20, -3.0, 30)
	k.on("crate_long", 18.8, -4.2, 70)
	k.on("cannon", 15.4, 2.6, 200)
	k.on("chest", 27.6, 4.6, 200)
	k.on("jug", 26.6, 5.0, 0)
	k.on("ceramic_vase", 25.4, -4.4, 0)
	k.spot("start", -44, 3, 270)
	for p: Array in [[-24, 0], [-4, 6], [14, -4], [32, 2], [6, 0]]: k.spot("enemy", p[0], p[1], 270)
	for p: Array in [[27, 6], [-12, -4], [44, 3]]: k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- a beach
func place_beach(k: Object) -> void:
	_wave(21, 0.02)
	var edge := func(x: float) -> float: return 2.0 + sin(x * 0.07) * 4.0 + sin(x * 0.19 + 1.0) * 1.4
	var high := func(x: float, z: float) -> float:
		var d: float = z - edge.call(x) # sea behind (minus), land in front
		var y := clampf(d * 0.075, -3.0, 1.5) + smoothstep(16.0, 30.0, d) * (3.0 + no.get_noise_2d(x, z) * 4.0)
		return y + no.get_noise_2d(x * 5.0, z * 5.0) * 0.12 * smoothstep(1.0, 5.0, d)
	var mark := func(x: float, z: float) -> Color:
		var d: float = z - edge.call(x)
		return Color(smoothstep(17.0, 24.0, d) * 0.9, 0, 1.0 - smoothstep(0.0, 3.4, d))
	k.terrain("terrain_shore", -60, -36, 60, 42, high, mark)
	k.box("water", Vector3(0, 0.0, -34), Vector3(150, 0.05, 90), 0.0, false, "Y")
	k.put("cliff_coast", -48, 4, 74, -2.4, 0.55)
	k.put("rocks_coast", 44, -22, 20, -0.5, 0.6)
	for r: Array in [["rocks_shore", -20, 0, 80], ["rocks_shore", 26, 4, 200], ["boulder", -12, 1, 0], ["boulder_flat", -10, 2.4, 0], ["rock_block", 32, 8, 0], ["boulder_big", 36, 12, 30]]: k.on(r[0], r[1], r[2], r[3], 1.1, 0.3)
	for i in 5: k.put("pier", 6, 3.0 - i * 3.36, 0, -2.4)
	k.put("ship_pinnace" if k.paths.has("ship_pinnace") else "ship_medium", -6, -14, 60, -1.0 if k.paths.has("ship_pinnace") else -2.2)
	var up := func(x: float, z: float) -> bool: return z - edge.call(x) > 14.0
	k.throw(["tree_wind", "tree_low", "tree_wind", "tree_olive"], 24, -56, 10, 56, 40, 5.0, up, 0.8, 1.3, 0.1)
	k.throw(["log", "log_big", "branches"], 9, -40, 6, 40, 20, 6.0, func(x: float, z: float) -> bool: return z - edge.call(x) > 3.0, 0.9, 1.3, 0.04)
	k.sow("grass_blades", 9000, -58, 10, 58, 41, func(x: float, z: float) -> bool: return z - edge.call(x) > 14.0 + no.get_noise_2d(x * 3.0, z * 3.0) * 8.0, 0.9, 1.9, 34.0, Color("#a9b872"), Color("#d8cf98"))
	k.sow("gazania", 300, -56, 8, 56, 34, func(x: float, z: float) -> bool: return z - edge.call(x) > 9.0, 0.9, 1.7, 34.0)
	for p: Array in [["barrel_wood", 9.4, 7.4, 0], ["crate_long", 10.6, 8.2, 30], ["basket_deep", 8.2, 8.6, 0], ["chair_plastic", 16, 9, 200], ["chair_plastic", 17.4, 9.2, 170], ["lantern_wood", 16.7, 8.2, 0]]: k.on(p[0], p[1], p[2], p[3])
	for e: Array in [[14.8, 8.0], [18.6, 8.0], [14.8, 10.8], [18.6, 10.8]]: k.box("planks", Vector3(e[0], k.y_at(e[0], e[1]) + 1.2, e[1]), Vector3(0.1, 2.6, 0.1))
	k.cloth("cloth_blue", Vector3(16.7, k.y_at(16.7, 9.4) + 2.4, 9.4), 4.2, 3.2, 0.25)
	k.spot("start", 12, 18, 0)
	for p: Array in [[-10, 9], [22, 9], [-26, 14], [0, 12]]: k.spot("enemy", p[0], p[1])
	for p: Array in [[10, 9.6], [34, 14], [-34, 14]]: k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- a road through the country
func place_country(k: Object) -> void:
	_wave(33, 0.016)
	var high := func(x: float, z: float) -> float:
		return smoothstep(5.0, 22.0, absf(z)) * (no.get_noise_2d(x, z) * 6.0 + 1.0) + no.get_noise_2d(x * 5.0, z * 5.0) * 0.1 * smoothstep(4.0, 8.0, absf(z)) - 0.12
	var mark := func(x: float, z: float) -> Color:
		return Color(maxf(1.0 - smoothstep(3.6, 5.2, absf(z)), (1.0 - smoothstep(1.2, 2.2, absf(x - 14.0))) * float(z < 0.0)), 0, 0)
	k.terrain("terrain_field", -60, -40, 60, 40, high, mark)
	k.box("asphalt", Vector3(0, -0.02, 0), Vector3(120, 0.12, 7.0))
	for i in 20: k.box("paint_white", Vector3(-57 + i * 6.0, 0.043, 0), Vector3(2.4, 0.006, 0.13), 0.0, false, "Y")
	for i in 7:
		if k.paths.has("power_pole"): k.on("power_pole", -54 + i * 18.0, 6.2, 90)
		if k.paths.has("street_lamp"): k.on("street_lamp", -45 + i * 18.0, -5.4, 0)
	var off := func(x: float, z: float) -> bool: return absf(z) > 8.0 and not (absf(x - 14.0) < 4.0 and z < 0.0) and Vector2(x - 14, z + 24).length() > 12.0
	k.throw(["tree_jacaranda"], 7, -56, -38, 56, 38, 18.0, func(x: float, z: float) -> bool: return absf(z) > 16.0 and Vector2(x - 14, z + 24).length() > 18.0, 0.55, 0.8, 0.2)
	k.throw(["tree_savanna", "tree_olive", "tree_wind"], 26, -58, -38, 58, 38, 6.0, off, 0.9, 1.5, 0.1)
	k.throw(["boulder", "moss_rock_small", "rocks_moss", "stump", "log"], 16, -50, -32, 50, 32, 5.0, off, 0.7, 1.2, 0.15)
	k.sow("grass_blades", 14000, -58, -39, 58, 39, func(x: float, z: float) -> bool: return absf(z) > 4.6 and not (absf(x - 14.0) < 1.9 and z < 0.0), 0.8, 1.7, 32.0, Color("#a2c47c"), Color("#dfd79c"))
	for w: Array in [["daisy", 420], ["periwinkle", 260], ["nettle", 160], ["dandelion", 260]]: k.sow(w[0], w[1], -56, -36, 56, 36, func(x: float, z: float) -> bool: return absf(z) > 5.2 and no.get_noise_2d(x * 2.0 + hash(w[0]) % 90, z * 2.0) > 0.08, 0.9, 1.6, 30.0)
	# an empty house at the end of the track
	k.on("factory_office", 14, -27, 0, 0.9, 0.25)
	k.put("car_pickup", 8.6, -17.6, 20, k.y_at(8.6, -17.6))
	for p: Array in [["barrel_steel", 20.4, -20.4, 0], ["barrel_blue", 21.1, -20.0, 0], ["generator", 19.0, -20.8, 0], ["tyre", 8.0, -14.6, 0], ["bench_wood", 11.4, -20.6, 0], ["trash_can_rust", 17.4, -21.0, 0], ["ladder", 8.4, -22.0, 10]]: k.on(p[0], p[1], p[2], p[3])
	for b: Array in [[-6, 1.4], [-6, -0.4], [-6, -2.2]]: k.put("barrier_concrete", b[0], b[1], 90, 0.04)
	k.put("car_4x4", -14, 1.9, 96, 0.04)
	k.put("car_bus_wreck", -38, -2.3, 84, 0.04)
	k.spot("start", 40, 1.6, 90)
	for p: Array in [[14, -14], [-10, -1], [-30, 1], [6, -12]]: k.spot("enemy", p[0], p[1], 90)
	for p: Array in [[14, -20], [-14, 4.6], [22, -18]]: k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- a pass in the snow
func place_snowpass(k: Object) -> void:
	_wave(52, 0.02)
	var way := _smooth([Vector2(0, 40), Vector2(-6, 24), Vector2(6, 10), Vector2(-2, -6), Vector2(-10, -20), Vector2(0, -40)])
	var high := func(x: float, z: float) -> float:
		var d := _near(way, x, z)
		return smoothstep(5.0, 24.0, d) * (8.0 + no.get_noise_2d(x, z) * 9.0) + no.get_noise_2d(x * 3.0, z * 3.0) * 0.4 + absf(z) * 0.03
	var mark := func(x: float, z: float) -> Color: return Color(clampf(1.0 - (_near(way, x, z) - 0.5) / 1.5, 0.0, 0.62), 0, 0)
	k.terrain("terrain_snow", -36, -42, 36, 42, high, mark)
	var off := func(x: float, z: float) -> bool: return _near(way, x, z) > 4.0
	k.throw(["tree_fir", "tree_fir_tall"], 70, -35, -41, 35, 41, 3.6, off, 0.8, 1.3, 0.2)
	k.throw(["boulder", "rock_block", "rock_tall", "moss_rock_tall"], 20, -32, -38, 32, 38, 5.0, off, 0.9, 1.8, 0.4)
	k.throw(["stump", "log", "log_big", "branches"], 10, -20, -34, 20, 34, 5.0, func(x: float, z: float) -> bool: return _near(way, x, z) > 2.4 and _near(way, x, z) < 8.0, 0.9, 1.3, 0.08)
	k.put("cliff_long", -22, -24, 100, k.y_at(-22, -24) - 3.0, 1.1)
	k.put("cliff_long", 20, 14, 280, k.y_at(20, 14) - 3.0, 1.1)
	k.on("fire_pit", -7, -14, 0)
	k.light(-7, k.y_at(-7, -14) + 0.6, -14, "#ff9a45", 2.2, 9.0)
	for p: Array in [["crate_military", -10.6, -13.0, 30], ["crate_long", -11.0, -15.6, 80], ["lantern_wood", -5.0, -16.0, 0], ["log_big", -4.6, -12.6, 40]]: k.on(p[0], p[1], p[2], p[3])
	k.spot("start", -0.6, 37, 0)
	for p: Array in [[-3, 22], [5, 9], [-3, -7], [-6, -27]]: k.spot("enemy", p[0], p[1])
	for p: Array in [[-9, -12], [3, -34]]: k.spot("item", p[0], p[1])
