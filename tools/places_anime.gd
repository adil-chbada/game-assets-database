extends RefCounted
## Drawn places, all from boxes and the drawn materials: a street in spring, a school.
const LIST := ["place_anime_street", "place_anime_school", "place_anime_class"]

func _bx(k: Object, m: String, o: Vector3, turn: float, at: Vector3, size: Vector3, solid := false, more := 0.0) -> void:
	k.box(m, o + Basis(Vector3.UP, deg_to_rad(turn)) * at, size, turn + more, solid)

## A window on a face that looks to +Z before it is turned.
func _window(k: Object, o: Vector3, turn: float, x: float, y: float, z: float, w: float, h: float, warm := false, bars := 1) -> void:
	_bx(k, "ink_glass_warm" if warm else "ink_glass", o, turn, Vector3(x, y, z + 0.01), Vector3(w, h, 0.03))
	for s: float in [-1.0, 1.0]:
		_bx(k, "ink_frame", o, turn, Vector3(x + s * w * 0.5, y, z + 0.03), Vector3(0.07, h + 0.07, 0.08))
		_bx(k, "ink_frame", o, turn, Vector3(x, y + s * h * 0.5, z + 0.03 + (0.03 if s < 0 else 0.0)), Vector3(w + 0.14, 0.07, 0.08 if s > 0 else 0.16))
	for i in bars: _bx(k, "ink_frame", o, turn, Vector3(x - w * 0.5 + w * (i + 1) / (bars + 1.0), y, z + 0.03), Vector3(0.05, h, 0.06))

func _roof(k: Object, m: String, o: Vector3, turn: float, w: float, d: float, y: float, high: float, over := 0.5) -> void:
	var b := Basis(Vector3.UP, deg_to_rad(turn))
	var p := func(x: float, h: float, z: float) -> Vector3: return o + b * Vector3(x, h, z)
	var hx := w * 0.5 + over
	var hz := d * 0.5 + over
	var y0 := y - high * over / (d * 0.5)
	var r := sqrt(hz * hz + (y + high - y0) * (y + high - y0))
	k._quad("Walls", m, p.call(-hx, y + high, 0), p.call(hx, y + high, 0), p.call(hx, y0, hz), p.call(-hx, y0, hz), Vector2(-hx, r), Vector2(hx, r), Vector2(hx, 0), Vector2(-hx, 0))
	k._quad("Walls", m, p.call(hx, y + high, 0), p.call(-hx, y + high, 0), p.call(-hx, y0, -hz), p.call(hx, y0, -hz), Vector2(-hx, r), Vector2(hx, r), Vector2(hx, 0), Vector2(-hx, 0))
	k.mat(m)
	_bx(k, m, o, turn, Vector3(0, y + high + 0.03, 0), Vector3(hx * 2.0, 0.16, 0.22))
	for s: float in [-1.0, 1.0]:
		_bx(k, "ink_frame", o, turn, Vector3(0, y0 - 0.02, s * hz), Vector3(hx * 2.0, 0.12, 0.09))

func _gable(k: Object, m: String, o: Vector3, turn: float, w: float, d: float, y: float, high: float) -> void:
	var b := Basis(Vector3.UP, deg_to_rad(turn))
	for s: float in [-1.0, 1.0]:
		var x := s * w * 0.5
		var a: Vector3 = o + b * Vector3(x, y, s * d * 0.5)
		var c: Vector3 = o + b * Vector3(x, y, -s * d * 0.5)
		var t: Vector3 = o + b * Vector3(x, y + high, 0)
		k._quad("Walls", m, a, t, t, c, Vector2(0, 0), Vector2(d * 0.5, high), Vector2(d * 0.5, high), Vector2(d, 0))

## A family house; its front looks to +Z before it is turned.
func _house(k: Object, x: float, z: float, turn: float, wall: String, roof: String, w := 7.0, d := 6.0, warm := false) -> void:
	var o := Vector3(x, 0, z)
	_bx(k, wall, o, turn, Vector3(0, 2.75, 0), Vector3(w, 5.5, d), true)
	_bx(k, "ink_block", o, turn, Vector3(0, 0.15, 0), Vector3(w + 0.1, 0.3, d + 0.1))
	_gable(k, wall, o, turn, w, d, 5.5, 1.7)
	_roof(k, roof, o, turn, w, d, 5.5, 1.7)
	var f := d * 0.5
	# the way in, with its own small roof
	_bx(k, "ink_wood_dark", o, turn, Vector3(-w * 0.28, 1.15, f + 0.02), Vector3(1.0, 2.1, 0.08))
	_bx(k, "ink_yellow", o, turn, Vector3(-w * 0.28 + 0.36, 1.1, f + 0.08), Vector3(0.05, 0.2, 0.05))
	_bx(k, roof, o, turn, Vector3(-w * 0.28, 2.5, f + 0.5), Vector3(1.9, 0.12, 1.1))
	_bx(k, "ink_lamp", o, turn, Vector3(-w * 0.28 + 0.75, 1.8, f + 0.06), Vector3(0.14, 0.22, 0.12))
	_bx(k, "ink_kerb", o, turn, Vector3(-w * 0.28, 0.1, f + 0.5), Vector3(1.6, 0.2, 1.0), true)
	_window(k, o, turn, w * 0.2, 1.45, f, 2.2, 1.3, warm)
	_window(k, o, turn, -w * 0.28, 4.1, f, 1.3, 1.1, not warm)
	_window(k, o, turn, w * 0.2, 3.95, f, 2.0, 1.7, false)
	# the balcony, with something hung out to dry
	_bx(k, "ink_kerb", o, turn, Vector3(w * 0.2, 2.95, f + 0.55), Vector3(3.0, 0.14, 1.1))
	for i in 11: _bx(k, "ink_frame", o, turn, Vector3(w * 0.2 - 1.45 + i * 0.29, 3.42, f + 1.06), Vector3(0.04, 0.85, 0.04))
	_bx(k, "ink_frame", o, turn, Vector3(w * 0.2, 3.86, f + 1.06), Vector3(3.0, 0.07, 0.07))
	for i in 3: _bx(k, ["ink_red", "ink_frame", "ink_blue"][i], o, turn, Vector3(w * 0.2 - 0.8 + i * 0.7, 4.15, f + 0.8), Vector3(0.5, 0.62, 0.03))
	_bx(k, "ink_metal", o, turn, Vector3(w * 0.2, 4.48, f + 0.8), Vector3(2.8, 0.03, 0.03))
	# the sides
	for s: float in [-1.0, 1.0]:
		var b := Basis(Vector3.UP, deg_to_rad(turn))
		for y: float in [1.5, 4.1]: _window(k, o + b * Vector3(s * w * 0.5, 0, 0), turn + s * 90.0, 0.6 * s, y, 0.0, 1.2, 1.0)
	_bx(k, "ink_frame", o, turn, Vector3(w * 0.5 - 0.7, 0.45, f + 0.35), Vector3(0.85, 0.65, 0.35), true) # the cooler
	_bx(k, "ink_dark", o, turn, Vector3(w * 0.5 - 0.78, 0.45, f + 0.535), Vector3(0.5, 0.5, 0.02))

func _fence(k: Object, x0: float, z0: float, x1: float, z1: float, gap: Array = []) -> void:
	k.wall("ink_block", x0, z0, x1, z1, 1.4, [[gap[0], gap[1], 0, 1.4]] if gap.size() else [], 0.16)
	var a := Vector3(x0, 0, z0)
	var v := Vector3(x1 - x0, 0, z1 - z0)
	var l := v.length()
	for r: Array in ([[0.0, gap[0]], [gap[1], l]] if gap.size() else [[0.0, l]]):
		var c: Vector3 = a + v.normalized() * (r[0] + r[1]) * 0.5
		k.box("ink_kerb", c + Vector3(0, 1.44, 0), Vector3(r[1] - r[0], 0.08, 0.26) if absf(v.x) > absf(v.z) else Vector3(0.26, 0.08, r[1] - r[0]), 0.0, false)
	if gap.size():
		for g: float in gap: k.box("ink_kerb", a + v.normalized() * g + Vector3(0, 0.85, 0), Vector3(0.36, 1.7, 0.36))

func _pole(k: Object, x: float, z: float, lamp := 0.0) -> void:
	k.box("ink_block", Vector3(x, 4.0, z), Vector3(0.26, 8.0, 0.26))
	for y: float in [7.4, 6.7]: k.box("ink_dark", Vector3(x, y, z), Vector3(0.12, 0.12, 2.0), 0.0, false)
	k.box("ink_metal", Vector3(x + 0.35, 6.0, z), Vector3(0.45, 0.9, 0.5), 0.0, false)
	k.box("ink_yellow", Vector3(x, 1.2, z), Vector3(0.28, 0.9, 0.28), 0.0, false)
	k.box("ink_dark", Vector3(x, 1.2, z), Vector3(0.285, 0.22, 0.285), 0.0, false)
	if lamp != 0.0:
		k.box("ink_metal", Vector3(x, 5.0, z + lamp * 0.6), Vector3(0.06, 0.06, 1.2), 0.0, false)
		k.box("ink_lamp", Vector3(x, 4.92, z + lamp * 1.15), Vector3(0.2, 0.12, 0.5), 0.0, false)

func _wire(k: Object, a: Vector3, b: Vector3, sag := 0.5) -> void:
	var n := 8
	for i in n:
		var p := a.lerp(b, float(i) / n) - Vector3.UP * sag * sin(PI * i / n)
		var q := a.lerp(b, float(i + 1) / n) - Vector3.UP * sag * sin(PI * (i + 1) / n)
		var s := Vector3.UP * 0.018
		k._quad("Ceiling", "ink_dark", p + s, q + s, q - s, p - s, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO)
	k.mat("ink_dark")

func _vending(k: Object, x: float, z: float, turn: float, m: String) -> void:
	var o := Vector3(x, 0, z)
	_bx(k, m, o, turn, Vector3(0, 0.95, 0), Vector3(1.0, 1.9, 0.75), true)
	_bx(k, "ink_lamp", o, turn, Vector3(0, 1.32, 0.38), Vector3(0.84, 0.88, 0.02))
	for j in 3:
		_bx(k, "ink_metal", o, turn, Vector3(0, 0.93 + j * 0.29, 0.41), Vector3(0.84, 0.03, 0.06))
		for i in 6: _bx(k, ["ink_red", "ink_blue", "ink_green", "ink_yellow", "ink_dark", "ink_wood"][(i * 5 + j * 2) % 6], o, turn, Vector3(-0.34 + i * 0.136, 1.05 + j * 0.29, 0.41), Vector3(0.075, 0.17, 0.05))
	_bx(k, "ink_dark", o, turn, Vector3(0, 0.4, 0.38), Vector3(0.7, 0.22, 0.03))
	_bx(k, "ink_metal", o, turn, Vector3(0.36, 0.72, 0.385), Vector3(0.12, 0.2, 0.03))

func _sakura(k: Object, list: Array) -> void:
	for t: Array in list:
		k.put("sakura" if t.size() < 4 else t[3], t[0], t[1], fmod(t[0] * 47.0 + t[1] * 13.0, 360.0), 0.0, t[2])
		k.disc("ink_petals", Vector3(t[0], 0.035, t[1]), 1.5 * t[2], 1.2 * t[2], 0.02, int(t[0] * 3.0))

# ---------------------------------------------------------------- a street in spring, 44 x 34 m
func place_anime_street(k: Object) -> void:
	k.floor_("ink_grass", -22, -17, 22, -9.6)
	k.floor_("ink_grass", -22, 3.9, 22, 17)
	k.floor_("ink_road", -22, -3, 22, 3)
	k.floor_("ink_road", 8, 3, 13, 17, 0.004)
	k.floor_("ink_pave", -22, -5.4, 22, -3, 0.12)
	k.floor_("ink_pave", -22, 3, 8, 3.9, 0.08)
	k.floor_("ink_pave", 13, 3, 22, 3.9, 0.08)
	k.box("ink_kerb", Vector3(0, 0.06, -3.05), Vector3(44, 0.14, 0.16))
	for x: float in range(-21, 22, 3): k.box("ink_line", Vector3(x, 0.012, 0), Vector3(1.5, 0.012, 0.12), 0.0, false, "Y")
	k.box("ink_line", Vector3(-7.5, 0.012, 2.8), Vector3(29, 0.012, 0.12), 0.0, false, "Y")
	for i in 7: k.box("ink_line", Vector3(4.6, 0.014, -2.55 + i * 0.85), Vector3(2.6, 0.012, 0.45), 0.0, false, "Y")
	k.box("ink_line", Vector3(10.5, 0.016, 3.5), Vector3(4.6, 0.012, 0.35), 0.0, false, "Y")
	# the river bank with its trees and rail
	k.floor_("ink_grass", -22, -9.6, 22, -5.4, 0.1)
	k.box("ink_water", Vector3(0, -0.35, -13.2), Vector3(44, 0.02, 5.6), 0.0, false, "Y")
	_sakura(k, [[-19, -7.2, 1.0], [-13.4, -7.4, 1.15], [-8, -7.1, 0.95], [-2.4, -7.5, 1.1], [3.4, -7.2, 1.0], [14.2, -7.4, 1.12], [19.6, -7.1, 0.95]])
	for i in 45:
		if i % 5 == 0: k.box("ink_metal", Vector3(-22 + i, 0.62, -9.5), Vector3(0.09, 1.05, 0.09), 0.0, false)
	for y: float in [0.45, 0.8, 1.14]: k.box("ink_metal", Vector3(0, y, -9.5), Vector3(44, 0.05, 0.05), 0.0, false)
	k.solid(Vector3(0, 1.0, -9.5), Vector3(44, 2.0, 0.2))
	# far bank
	for x: float in [-18, -10.5, -3, 4.6, 12.3, 19]: _house(k, x, -20.6, 0, ["ink_wall_rose", "ink_wall_cream", "ink_wall_blue"][absi(int(x)) % 3], ["ink_roof_grey", "ink_roof_blue", "ink_roof_red"][absi(int(x * 2)) % 3], 6.0, 5.0, int(x) % 2 == 0)
	k.floor_("ink_grass", -22, -24, 22, -16)
	k.box("ink_block", Vector3(0, -0.4, -16.0), Vector3(44, 1.0, 0.3), 0.0, false)
	# benches by the water
	for x: float in [-10.7, 0.5, 11.2]:
		for j in 3: k.box("ink_wood", Vector3(x, 0.52, -6.1 + j * 0.16), Vector3(1.7, 0.05, 0.13), 0.0, false)
		k.solid(Vector3(x, 0.35, -5.95), Vector3(1.7, 0.6, 0.5))
		for s: float in [-0.7, 0.7]: k.box("ink_metal", Vector3(x + s, 0.3, -5.95), Vector3(0.07, 0.42, 0.42), 0.0, false)
	# homes along the street
	for h: Array in [[-17.6, "ink_wall_cream", "ink_roof_blue", 1.9], [-8.6, "ink_wall_blue", "ink_roof_grey", 1.7]]:
		_house(k, h[0], 11.4, 180, h[1], h[2], 7.0, 6.0, h[0] < -10)
		_fence(k, h[0] - 4.3, 4.0, h[0] + 4.3, 4.0, [4.3 + h[3] - 0.7, 4.3 + h[3] + 0.9])
		_fence(k, h[0] + 4.3, 4.0, h[0] + 4.3, 15.0)
		k.floor_("ink_pave", h[0] + h[3] - 0.6, 4.1, h[0] + h[3] + 0.8, 8.2, 0.03)
		k.box("ink_hedge", Vector3(h[0] - 2.3, 0.75, 4.7), Vector3(3.6, 1.5, 0.8))
		k.put("sakura_small", h[0] - 3.0, 6.6, 40, 0, 0.9)
	_fence(k, -21.9, 4.0, -21.9, 15.0)
	# the corner shop
	var o := Vector3(2.0, 0, 9.4)
	k.box("ink_wall_white", Vector3(2.0, 3.4, 11.4), Vector3(9.4, 6.8, 8.0))
	k.box("ink_kerb", Vector3(2.0, 6.9, 11.4), Vector3(9.8, 0.25, 8.4), 0.0, false)
	k.box("ink_blue", Vector3(2.0, 3.25, 7.3), Vector3(9.4, 0.85, 0.16), 0.0, false)
	for i in 5: k.box("ink_frame", Vector3(-0.4 + i * 1.2, 3.25, 7.2), Vector3([0.7, 0.5, 0.8, 0.45, 0.7][i], [0.5, 0.42, 0.46, 0.5, 0.4][i], 0.04), 0.0, false)
	_window(k, o + Vector3(0, 0, -2.0), 180, 2.0, 1.45, 0.0, 4.6, 2.2, true, 3)
	_window(k, o + Vector3(0, 0, -2.0), 180, -2.2, 1.25, 0.0, 2.2, 2.4, true, 1)
	for x: float in [-1.0, 2.2, 5.2]: _window(k, o + Vector3(0, 0, -2.0), 180, 2.0 - x, 5.1, 0.0, 1.7, 1.3)
	for y: float in [1.6, 5.1]: _window(k, Vector3(6.7, 0, 11.4), 90, 0.0, y, 0.0, 2.6, 1.4, y < 2.0)
	k.box("ink_awning", Vector3(2.0, 2.72, 6.75), Vector3(9.4, 0.06, 1.3), 0.0, false)
	k.box("ink_awning", Vector3(2.0, 2.6, 6.1), Vector3(9.4, 0.24, 0.04), 0.0, false)
	k.floor_("ink_pave", -3.0, 3.9, 7.9, 7.4, 0.1)
	_vending(k, -2.0, 6.9, 180, "ink_red")
	_vending(k, -0.9, 6.9, 180, "ink_frame")
	for i in 3: # crates of fruit in front
		k.box("ink_wood", Vector3(1.2 + i * 0.85, 0.42, 6.7), Vector3(0.75, 0.65, 0.55))
		for j in 9: k.box(["ink_red", "ink_yellow", "ink_green"][i], Vector3(0.98 + i * 0.85 + (j % 3) * 0.22, 0.79, 6.52 + (j / 3) * 0.18), Vector3(0.15, 0.13, 0.14), j * 23.0, false)
	# across the side road
	_house(k, 18.3, 11.4, 180, "ink_wall_rose", "ink_roof_red", 6.6, 6.0, true)
	_fence(k, 13.3, 4.0, 22, 4.0, [6.1, 7.7])
	_fence(k, 13.3, 4.0, 13.3, 17.0)
	k.box("ink_hedge", Vector3(15.6, 0.75, 4.8), Vector3(3.6, 1.5, 0.9))
	k.put("sakura_small", 21.0, 6.8, 10, 0, 1.0)
	# poles and wires
	for x: float in [-20.6, -7.0, 7.4, 20.8]: _pole(k, x, 3.45, -1.0)
	for r: Array in [[-20.6, -7.0], [-7.0, 7.4], [7.4, 20.8]]:
		for w: Array in [[7.4, -0.9], [7.4, 0.9], [7.4, 0.0], [6.7, -0.9], [6.7, 0.9]]: _wire(k, Vector3(r[0], w[0], 3.45 + w[1]), Vector3(r[1], w[0], 3.45 + w[1]), 0.55 if w[0] > 7.0 else 0.75)
	# a round mirror, a stop sign, a post box
	k.box("ink_yellow", Vector3(13.5, 1.5, 3.3), Vector3(0.09, 3.0, 0.09))
	k.box("ink_yellow", Vector3(13.5, 2.9, 3.18), Vector3(0.78, 0.78, 0.08), 0.0, false)
	k.box("ink_glass", Vector3(13.5, 2.9, 3.13), Vector3(0.62, 0.62, 0.03), 0.0, false)
	k.box("ink_metal", Vector3(7.8, 1.3, 4.3), Vector3(0.07, 2.6, 0.07), 0.0, false)
	k.box("ink_red", Vector3(7.8, 2.5, 4.36), Vector3(0.66, 0.6, 0.04), 0.0, false)
	k.box("ink_frame", Vector3(7.8, 2.5, 4.39), Vector3(0.42, 0.12, 0.02), 0.0, false)
	k.box("ink_red", Vector3(-3.7, 0.75, 4.6), Vector3(0.5, 1.3, 0.45))
	k.box("ink_dark", Vector3(-3.7, 1.15, 4.36), Vector3(0.32, 0.06, 0.02), 0.0, false)
	for p: Array in [[-15, 0.9], [-6, 1.8], [6.8, -1.4], [12, 1.0], [17, -0.8]]: k.disc("ink_petals", Vector3(p[0], 0.02, p[1]), 0.7, 0.45, 0.01, int(p[0]))
	k.solid(Vector3(-22.1, 2, 0), Vector3(0.2, 4, 34))
	k.solid(Vector3(22.1, 2, 0), Vector3(0.2, 4, 34))
	k.solid(Vector3(10.5, 2, 17.1), Vector3(6, 4, 0.2))
	k.spot("start", -19.5, -0.6, 270)
	for e: Array in [[-3, 0], [8, -1.5], [17.5, 1], [10.5, 12], [-12, -4.5]]: k.spot("enemy", e[0], e[1], 180)
	for i: Array in [[-10.7, -4.6], [3.5, 5.2], [10.5, 15], [20, -4.2]]: k.spot("item", i[0], i[1])

# ---------------------------------------------------------------- a school and its yard, 46 x 40 m
func place_anime_school(k: Object) -> void:
	k.floor_("ink_yard", -23, -4, 23, 18)
	k.floor_("ink_grass", -23, -20, 23, -4)
	k.floor_("ink_pave", -2.4, -3.9, 2.4, 20, 0.02)
	k.floor_("ink_road", -23, 18.4, 23, 24, -0.02)
	k.floor_("ink_pave", -23, 18, 23, 19.6, 0.03)
	# the building: three floors, the middle one step forward, with a hall you can enter
	var z0 := -5.0 # the front
	for s: float in [-1.0, 1.0]:
		k.box("ink_wall_white", Vector3(s * 12.5, 5.2, z0 - 4.5), Vector3(17, 10.4, 9))
		k.box("ink_kerb", Vector3(s * 12.5, 10.55, z0 - 4.5), Vector3(17.3, 0.3, 9.3), 0.0, false)
		for f in 3:
			k.box("ink_kerb", Vector3(s * 12.5, 0.55 + f * 3.3 if f else 0.3, z0 + 0.04), Vector3(17, 0.12 if f else 0.6, 0.12), 0.0, false)
			for i in 5: _window(k, Vector3(s * 12.5, 0, z0), 0, -6.6 + i * 3.3, 2.05 + f * 3.3, 0.0, 2.5, 1.7, (i + f) % 5 == 2, 2)
		for i in 9: k.box("ink_metal", Vector3(s * 12.5 - 8 + i * 2, 11.2, z0 - 0.2), Vector3(0.06, 1.2, 0.06), 0.0, false)
		for y: float in [11.25, 11.75]: k.box("ink_metal", Vector3(s * 12.5, y, z0 - 0.2), Vector3(17, 0.05, 0.05), 0.0, false)
		k.box("ink_hedge", Vector3(s * 12.8, 0.45, z0 + 1.1), Vector3(14, 0.9, 0.9))
	# the hall
	k.floor_("ink_floor", -4, -14, 4, z0 + 1.0, 0.12)
	k.box("ink_kerb", Vector3(0, 0.05, z0 + 1.4), Vector3(8, 0.1, 0.8))
	k.wall("ink_wall_white", -4, z0 + 1.0, 4, z0 + 1.0, 3.3, [[1.2, 6.8, 0, 2.7]], 0.3)
	k.wall("ink_wall_cream", -4, -14, 4, -14, 3.3, [[2.6, 5.4, 1.0, 2.5]], 0.2)
	for s: float in [-1.0, 1.0]: k.wall("ink_wall_cream", s * 4, -14, s * 4, z0 + 1.0, 3.3, [], 0.12)
	_window(k, Vector3(0, 0, -14.0), 0, 0, 1.75, -0.1, 2.8, 1.5, false, 2)
	k.box("ink_wall_white", Vector3(0, 7.9, -9.0), Vector3(8.2, 9.2, 10.4), 0.0, true, "xXyYzZ", "Ceiling")
	k.box("ink_roof_blue", Vector3(0, 12.6, -9.0), Vector3(8.8, 0.3, 11.0), 0.0, false, "xXyYzZ", "Ceiling")
	for y: float in [4.95, 8.25]: _window(k, Vector3(0, 0, z0 + 1.2), 0, 0.0, y, 0.0, 5.4, 1.7, false, 4)
	# the clock
	for t in 4: k.box("ink_dark", Vector3(0, 10.9, z0 + 1.24), Vector3(1.7, 1.7, 0.06), 0.0, false) if t == 0 else null
	k.box("ink_frame", Vector3(0, 10.9, z0 + 1.28), Vector3(1.5, 1.5, 0.06), 0.0, false)
	k.box("ink_dark", Vector3(0, 11.15, z0 + 1.32), Vector3(0.08, 0.55, 0.03), 0.0, false)
	k.box("ink_dark", Vector3(0.18, 10.9, z0 + 1.32), Vector3(0.42, 0.08, 0.03), 0.0, false)
	for i in 4: k.box("ink_dark", Vector3([0.0, 0.62, 0.0, -0.62][i], 10.9 + [0.62, 0.0, -0.62, 0.0][i], z0 + 1.32), Vector3(0.09, 0.09, 0.03), 0.0, false)
	k.box("ink_kerb", Vector3(0, 3.35, z0 + 1.9), Vector3(7.4, 0.2, 2.2), 0.0, false)
	for s: float in [-1.0, 1.0]: k.box("ink_kerb", Vector3(s * 3.4, 1.65, z0 + 2.7), Vector3(0.3, 3.3, 0.3))
	# shoe lockers, a board with papers, a lamp
	for x: float in [-2.6, 0.0, 2.6]:
		k.box("ink_wood", Vector3(x, 0.92, -8.2), Vector3(0.5, 1.6, 3.6))
		for j in 4:
			for i in 7: k.box("ink_dark", Vector3(x, 0.38 + j * 0.38, -9.75 + i * 0.52), Vector3(0.52, 0.27, 0.4), 0.0, false, "xX")
	k.box("ink_board", Vector3(-3.92, 1.7, -11.6), Vector3(0.06, 1.2, 2.4), 0.0, false)
	for i in 6: k.box(["ink_frame", "ink_yellow", "ink_frame", "ink_petals", "ink_frame", "ink_wall_blue"][i], Vector3(-3.88, 1.95 - (i / 3) * 0.5, -12.4 + (i % 3) * 0.75), Vector3(0.02, 0.38, 0.3), 0.0, false)
	k.box("ink_lamp", Vector3(0, 3.22, -10.0), Vector3(1.4, 0.06, 0.2), 0.0, false, "xXyzZ", "Ceiling")
	k.light(0, 2.8, -10.0, "#fff1d6", 1.6, 9.0)
	# the yard: a running track, goals, a fountain to drink from
	for r: Array in [[14, 7.5, 13.4, 8.6, "ink_track"], [14, 7.5, 9.6, 5.2, "ink_yard"]]: k.box(r[4], Vector3(r[0], 0.012 if r[4] == "ink_track" else 0.02, r[1]), Vector3(r[2], 0.01, r[3]), 0.0, false, "Y")
	for q: float in [1.0, 2.0, 3.0]:
		for s: float in [-1.0, 1.0]:
			k.box("ink_line", Vector3(14, 0.03, 7.5 + s * (2.6 + q * 0.42)), Vector3(9.6 + q * 0.95, 0.008, 0.05), 0.0, false, "Y")
			k.box("ink_line", Vector3(14 + s * (4.8 + q * 0.475), 0.03, 7.5), Vector3(0.05, 0.008, 5.2 + q * 0.84), 0.0, false, "Y")
	for s: float in [-1.0, 1.0]:
		for y: float in [-1.4, 1.4]: k.box("ink_frame", Vector3(14 + s * 4.2, 1.0, 7.5 + y), Vector3(0.09, 2.0, 0.09))
		k.box("ink_frame", Vector3(14 + s * 4.2, 2.0, 7.5), Vector3(0.09, 0.09, 2.9), 0.0, false)
	k.box("ink_block", Vector3(-12, 0.45, -1.6), Vector3(4.0, 0.9, 0.9))
	k.box("ink_glass", Vector3(-12, 0.91, -1.6), Vector3(3.7, 0.02, 0.6), 0.0, false, "Y")
	for i in 5: k.box("ink_metal", Vector3(-13.5 + i * 0.75, 1.1, -1.75), Vector3(0.06, 0.36, 0.06), 0.0, false)
	# a flag pole, benches under the trees
	k.box("ink_metal", Vector3(5.2, 4.5, 1.0), Vector3(0.09, 9.0, 0.09))
	k.box("ink_blue", Vector3(5.95, 8.2, 1.0), Vector3(1.4, 0.95, 0.02), 0.0, false)
	k.box("ink_yellow", Vector3(5.95, 8.2, 1.0), Vector3(1.4, 0.2, 0.03), 0.0, false)
	for x: float in [-19, -14, -9]:
		k.box("ink_wood", Vector3(x, 0.45, 9.6), Vector3(1.9, 0.09, 0.5), 0.0, false)
		k.solid(Vector3(x, 0.25, 9.6), Vector3(1.9, 0.5, 0.5))
		for s: float in [-0.75, 0.75]: k.box("ink_metal", Vector3(x + s, 0.22, 9.6), Vector3(0.07, 0.42, 0.4), 0.0, false)
	_sakura(k, [[-20.6, 13.4, 1.15], [-15.2, 14.2, 1.0], [-9.8, 13.6, 1.1], [-4.6, 14.4, 1.0], [4.8, 14.4, 1.05], [21.2, 14.6, 1.0], [-20.8, 5.4, 1.0], [-20.4, -1.4, 0.95], [21.4, -1.0, 0.95]])
	# the wall and the gate to the street
	_fence(k, -23, 18, 23, 18, [19.8, 26.2])
	_fence(k, -23, -14, -23, 18)
	_fence(k, 23, -14, 23, 18)
	for s: float in [-1.0, 1.0]:
		k.box("ink_wall_cream", Vector3(s * 3.4, 1.25, 18), Vector3(0.9, 2.5, 0.9))
		k.box("ink_kerb", Vector3(s * 3.4, 2.56, 18), Vector3(1.1, 0.14, 1.1), 0.0, false)
	k.box("ink_dark", Vector3(-3.4, 1.5, 18.47), Vector3(0.45, 1.3, 0.03), 0.0, false)
	for i in 9: k.box("ink_dark", Vector3(3.9 + i * 0.32, 0.85, 17.7), Vector3(0.05, 1.5, 0.05), 0.0, false) # the gate, slid open
	for y: float in [0.15, 1.6]: k.box("ink_dark", Vector3(5.2, y, 17.7), Vector3(2.9, 0.08, 0.08), 0.0, false)
	for i in 7: k.box("ink_line", Vector3(-2.6 + i * 0.85, 0.0, 21.8), Vector3(0.45, 0.012, 3.4), 0.0, false, "Y")
	for x: float in [-17.0, 11.0]: _pole(k, x, 20.0, 1.0)
	for w: Array in [[7.4, -0.9], [7.4, 0.9], [6.7, 0.0]]: _wire(k, Vector3(-17, w[0], 20 + w[1]), Vector3(11, w[0], 20 + w[1]), 1.0)
	k.solid(Vector3(0, 2, 24.1), Vector3(46, 4, 0.2))
	for s: float in [-1.0, 1.0]: k.solid(Vector3(s * 23.1, 2, 21), Vector3(0.2, 4, 6.4))
	k.solid(Vector3(0, 4.0, -14.2), Vector3(46, 8, 0.2))
	k.spot("start", 0, 20.6, 0)
	for e: Array in [[-10, 5], [9, 2], [14, 7.5], [0, 2], [1.3, -12.4]]: k.spot("enemy", e[0], e[1], 180)
	for i: Array in [[-14, 11], [18.6, 12], [-1.3, -12.6], [-17, -2.5]]: k.spot("item", i[0], i[1])

# ---------------------------------------------------------------- a classroom and its corridor, 9 x 11 m
func place_anime_class(k: Object) -> void:
	var h := 3.1
	k.floor_("ink_floor", -4.5, -4, 4.5, 4)
	k.floor_("ink_kerb", -4.5, 4, 4.5, 6.6)
	k.ceiling("ink_wall_white", -4.6, -4.1, 4.6, 6.7, h)
	k.wall("ink_wall_cream", -4.5, -4, 4.5, -4, h, [[0.6, 2.9, 0.95, 2.6], [3.35, 5.65, 0.95, 2.6], [6.1, 8.4, 0.95, 2.6]], 0.2)
	k.wall("ink_wall_cream", -4.5, 4, 4.5, 4, h, [[0.35, 1.45, 0, 2.2], [2.2, 4.2, 1.2, 2.3], [4.8, 6.8, 1.2, 2.3], [7.55, 8.65, 0, 2.2]], 0.16)
	k.wall("ink_wall_cream", -4.5, -4, -4.5, 6.6, h)
	k.wall("ink_wall_cream", 4.5, -4, 4.5, 6.6, h)
	k.wall("ink_wall_cream", -4.5, 6.6, 4.5, 6.6, h, [[1.0, 3.8, 1.0, 2.5], [5.2, 8.0, 1.0, 2.5]], 0.2)
	for x: float in [-2.75, 0.0, 2.75]: _window(k, Vector3(x, 0, -4), 0, 0, 1.78, -0.03, 2.3, 1.62, false, 1)
	for x: float in [-1.3, 1.3]: _window(k, Vector3(x, 0, 4), 180, 0, 1.75, -0.03, 2.0, 1.1, true, 1)
	for x: float in [-2.1, 2.1]: _window(k, Vector3(x, 0, 6.6), 180, 0, 1.75, -0.03, 2.8, 1.5, false, 2)
	for x: float in [-4.15, 4.15]: # curtains
		k.box("ink_awning_blue" if x == 0.0 else "ink_wall_blue", Vector3(x, 1.75, -3.8), Vector3(0.45, 1.9, 0.08), 0.0, false)
	# the board, the teacher's desk on its step
	k.box("ink_wood", Vector3(-3.75, 0.08, 0), Vector3(1.4, 0.16, 5.2))
	k.box("ink_board", Vector3(-4.36, 1.75, 0), Vector3(0.05, 1.25, 4.4), 0.0, false)
	for y: float in [1.1, 2.4]: k.box("ink_wood", Vector3(-4.34, y, 0), Vector3(0.1, 0.08, 4.55), 0.0, false)
	for i in 5: k.box("ink_line", Vector3(-4.33, 2.05 - (i % 3) * 0.22, -1.4 + i * 0.35), Vector3(0.01, 0.05, 0.6 - 0.1 * (i % 2)), 0.0, false)
	k.box("ink_wood", Vector3(-3.55, 0.62, 0.0), Vector3(0.6, 0.92, 1.3))
	k.box("ink_lamp", Vector3(-4.33, 2.72, 0), Vector3(0.06, 0.36, 0.36), 0.0, false)
	k.box("ink_dark", Vector3(-4.29, 2.77, 0), Vector3(0.02, 0.14, 0.03), 0.0, false)
	k.box("ink_dark", Vector3(-4.29, 2.72, 0.05), Vector3(0.02, 0.03, 0.12), 0.0, false)
	for i in 4:
		for j in 5:
			var x := -1.75 + i * 1.45 + 0.04 * sin(i * 3.0 + j)
			var z := -2.45 + j * 1.2 + 0.05 * sin(j * 5.0 + i)
			var t := 90.0 + 5.0 * sin(i * 7.0 + j * 3.0)
			k.part("anime_town", "desk", x, z, t)
			k.part("anime_town", "chair", x + 0.48 + 0.1 * float((i + j) % 3 == 0), z, t + 180.0 + (24.0 if (i * 5 + j) % 7 == 3 else 0.0))
			if (i * 3 + j) % 4 == 1: k.box(["ink_red", "ink_blue", "ink_green"][(i + j) % 3], Vector3(x, 0.765, z + 0.05), Vector3(0.2, 0.04, 0.28), 14.0 * j, false)
			if (i + j * 2) % 5 == 0: k.box(["ink_dark", "ink_wood_dark", "ink_blue"][(i + j) % 3], Vector3(x, 0.45, z + 0.42), Vector3(0.36, 0.32, 0.12), 0.0, false)
	k.part("anime_town", "lockers", 4.2, 0.6, 90)
	k.box("ink_board", Vector3(4.37, 2.3, 0.6), Vector3(0.04, 0.9, 3.0), 0.0, false)
	for i in 8: k.box(["ink_frame", "ink_yellow", "ink_frame", "ink_wall_rose"][i % 4], Vector3(4.34, 2.5 - (i / 4) * 0.4, -0.5 + (i % 4) * 0.7), Vector3(0.02, 0.32, 0.26), 0.0, false)
	for x: float in [-2.0, 1.6]:
		for z: float in [-2.0, 1.6, 5.3]:
			k.box("ink_lamp", Vector3(x, h - 0.05, z), Vector3(1.3, 0.05, 0.16), 0.0, false, "xXyzZ", "Ceiling")
	for x: float in [-2.2, 2.2]: k.light(x, 2.6, 0, "#fff4dc", 1.1, 7.0)
	k.light(0, 2.6, 5.3, "#eef4ff", 0.8, 6.0)
	k.spot("start", 3.9, 5.3, 90)
	for e: Array in [[-3.0, 2.9], [-0.9, 3.4], [-2.6, 5.3]]: k.spot("enemy", e[0], e[1], 0)
	for i: Array in [[-3.8, 2.0], [3.3, -3.4]]: k.spot("item", i[0], i[1])
