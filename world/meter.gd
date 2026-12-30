class_name Meter
extends Node
## Reads what a frame costs: processor and graphics card apart, draw calls, triangles, video memory.

var cpu := 0.0
var gpu := 0.0
var frame := 0.0
var draws := 0
var tris := 0
var vram := 0.0
var vram_tex := 0.0
var vram_buf := 0.0
var _vp: RID
var _last := 0
var log: Array = []
var recording := false

func _ready() -> void:
	_vp = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(_vp, true)
	process_mode = Node.PROCESS_MODE_ALWAYS

func _exit_tree() -> void:
	RenderingServer.viewport_set_measure_render_time(_vp, false)

func _process(_d: float) -> void:
	var now := Time.get_ticks_usec()
	if _last > 0:
		frame = (now - _last) / 1000.0
	_last = now
	cpu = RenderingServer.viewport_get_measured_render_time_cpu(_vp) + RenderingServer.get_frame_setup_time_cpu() + Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
	gpu = RenderingServer.viewport_get_measured_render_time_gpu(_vp)
	draws = int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	tris = int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	vram = Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)
	vram_tex = Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED)
	vram_buf = Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED)
	if recording:
		log.append([frame, cpu, gpu])

## The middle value of many frames, so one slow frame changes nothing.
func sample(skip: int, frames: int, max_ms: float = 1500.0) -> Dictionary:
	for i in skip:
		await get_tree().process_frame
	log.clear()
	recording = true
	var t := Time.get_ticks_msec()
	while log.size() < frames and (log.size() < 6 or Time.get_ticks_msec() - t < max_ms):
		await get_tree().process_frame
	recording = false
	var out := {"frames": log.size(), "draws": draws, "tris": tris}
	for k in 3:
		var a := log.map(func(e: Array) -> float: return e[k])
		a.sort()
		out[["frame", "cpu", "gpu"][k]] = a[a.size() / 2]
	return out

static func unlock() -> void:
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)

static func relock() -> void:
	if OS.has_feature("mobile"):
		Engine.max_fps = 60
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED)
