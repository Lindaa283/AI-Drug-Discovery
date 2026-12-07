extends Node3D
const Model = preload("res://molecule.gd")
const INK := Color("#ebf3ee")
const MUTED := Color("#a5bac2")
const MINT := Color("#8ce5c0")
const CORAL := Color("#ff967a")
const SLOT_X := 0.43
const HIT_WIDTH := 0.37
const DECK_Z := -1.95
var board := Node3D.new()
var deck := Node3D.new()
var origin := XROrigin3D.new()
var eyes: Camera3D
var xr_active := false
var aligned := false
var rounds: Array
var round_id := 0
var score := 0
var correct_slot := 0
var locked := false
var finished := false
var show_h := false
var models: Array = []
var slot_titles: Array[Label3D] = []
var title: Label3D
var subtitle: Label3D
var progress: Label3D
var feedback: Label3D
var controls: Label3D
var footer: Label3D
var hydrogen_key: Label3D
var pressed_slot := -1
var press_start := Vector2.ZERO
var dragged := false
var grabs := {}
var last_hand_basis := {}
var controllers: Array[XRController3D] = []
var pointers: Array[MeshInstance3D] = []
var order: Array = [0, 1, 2, 3]
var rng := RandomNumberGenerator.new()

func _ready() -> void:
	rng.randomize()
	rounds = JSON.parse_string(FileAccess.get_file_as_string("res://rounds.json"))
	add_child(origin)
	var runtime := XRServer.find_interface("OpenXR")
	if runtime and runtime.is_initialized():
		xr_active = true
		get_viewport().use_xr = true
		eyes = XRCamera3D.new()
	else:
		eyes = Camera3D.new()
		eyes.position.y = 1.55
		eyes.fov = 58
		eyes.keep_aspect = Camera3D.KEEP_WIDTH
	origin.add_child(eyes)
	eyes.current = true
	add_child(board)
	board.position = Vector3(0, 1.55, DECK_Z)
	board.add_child(deck)
	make_light(Vector3(-0.5, 0.7, 1), 1.15)
	make_light(Vector3(0.7, 0.2, 0.6), 0.55)
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#101d2c")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#e0eef4")
	env.ambient_light_energy = 0.62
	world.environment = env
	add_child(world)
	if xr_active:
		for hand in [&"left_hand", &"right_hand"]:
			add_controller(hand)
	start_case()

func make_light(direction: Vector3, energy: float) -> void:
	var light := DirectionalLight3D.new()
	add_child(light)
	light.position = direction
	light.look_at(Vector3.ZERO, Vector3.UP)
	light.light_energy = energy

func label_at(parent: Node3D, message: String, p: Vector3, size: int, tint: Color) -> Label3D:
	var label := Label3D.new()
	label.text = message
	label.font_size = size
	label.pixel_size = 0.00145
	label.modulate = tint
	label.outline_size = 0
	label.position = p
	label.double_sided = false
	parent.add_child(label)
	return label

func slab(p: Vector3, dimensions: Vector3, tint: Color) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = dimensions
	var panel := MeshInstance3D.new()
	panel.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = tint
	panel.material_override = mat
	panel.position = p
	deck.add_child(panel)
	return panel

func start_case() -> void:
	for child in deck.get_children():
		deck.remove_child(child)
		child.queue_free()
	grabs.clear()
	pressed_slot = -1
	models.clear()
	slot_titles.clear()
	locked = false
	finished = false
	var item: Dictionary = rounds[order[round_id]]
	correct_slot = rng.randi_range(0, 1)
	slab(Vector3(0, 0.04, -0.29), Vector3(1.75, 1.17, 0.035), Color("#152a39"))
	slab(Vector3(0, 0.538, -0.24), Vector3(1.56, 0.003, 0.006), Color("#537682"))
	progress = label_at(deck, "ISOMER ROOM     /     %s      •      CASE %02d / %02d" % [item.group.to_upper(), round_id + 1, rounds.size()], Vector3(0, 0.59, -0.22), 18, MINT)
	title = label_at(deck, item.prompt, Vector3(0, 0.426, -0.2), 39, INK)
	subtitle = label_at(deck, item.clue, Vector3(0, 0.333, -0.20), 19, MUTED)
	for slot in 2:
		var x := -SLOT_X if slot == 0 else SLOT_X
		slab(Vector3(x, 0.01, -0.245), Vector3(0.78, 0.48, 0.01), Color("#1b3344"))
		var model = Model.new()
		deck.add_child(model)
		model.position = Vector3(x, 0.062, -0.025)
		model.scale = Vector3.ONE * 0.91
		model.rotation_degrees = Vector3(-12, 8, 8 if slot == 0 else -8)
		model.build(item.models[0 if slot == correct_slot else 1])
		model.set_hydrogen(show_h)
		models.append(model)
		slot_titles.append(label_at(deck, ("A" if slot == 0 else "B") + "    /    " + item.formula, Vector3(x, -0.173, -0.03), 19, INK))
	feedback = label_at(deck, "", Vector3(0, -0.287, -0.15), 18, INK)
	feedback.width = 1080
	feedback.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	controls = label_at(deck, "", Vector3(0, -0.43, -0.12), 21, MINT)
	hydrogen_key = label_at(deck, "", Vector3(0, -0.532, -0.14), 17, MUTED)
	footer = label_at(deck, "C  Steel blue     O  Coral     H  Ivory     /     Double lines = double bond", Vector3(0, -0.633, -0.22), 15, MUTED)
	refresh_controls()

func refresh_controls() -> void:
	if finished:
		controls.text = "PLAY AGAIN"
	elif locked:
		controls.text = "VIEW RESULT   →" if round_id == rounds.size() - 1 else "NEXT CASE   →"
	else:
		controls.text = "Point + trigger to choose   ·   Grip + turn to rotate" if xr_active else "Tap to choose   ·   Drag a model to rotate"
	hydrogen_key.text = "H  /  Hide hydrogens" if show_h else "H  /  Show hydrogens"

func select_slot(slot: int) -> void:
	if locked or finished or slot < 0 or slot > 1:
		return
	locked = true
	if slot == correct_slot:
		score += 1
	var item: Dictionary = rounds[order[round_id]]
	for i in 2:
		slot_titles[i].text = item.models[0 if i == correct_slot else 1].name
		slot_titles[i].modulate = MINT if i == correct_slot else MUTED
	feedback.text = ("Correct. " if slot == correct_slot else "Look again. ") + item.reason
	refresh_controls()

func advance() -> void:
	if finished:
		score = 0
		round_id = 0
		order.shuffle()
		start_case()
	elif locked and round_id < rounds.size() - 1:
		round_id += 1
		start_case()
	elif locked:
		finished = true
		title.text = "%d / %d correct" % [score, rounds.size()]
		subtitle.text = "Four pairs compared. Replay to practice with a new layout."
		progress.text = "ISOMER ROOM     /     SESSION COMPLETE"
		feedback.text = ""
		refresh_controls()

func toggle_h() -> void:
	show_h = not show_h
	for model in models:
		model.set_hydrogen(show_h)
	refresh_controls()

func point_on_board(ray_origin: Vector3, ray_direction: Vector3) -> Vector3:
	var start := board.to_local(ray_origin)
	var dir := board.global_transform.basis.inverse() * ray_direction
	if dir.z >= -0.001:
		return Vector3.INF
	var t := -start.z / dir.z
	return start + dir * t if t > 0 else Vector3.INF

func zone(p: Vector3) -> int:
	if not p.is_finite():
		return -1
	if absf(p.y - 0.015) < 0.245:
		for slot in 2:
			if absf(p.x - (-SLOT_X if slot == 0 else SLOT_X)) < HIT_WIDTH:
				return slot
	if absf(p.x) < 0.72:
		if p.y > -0.479 and p.y < -0.358:
			return 2
		if p.y > -0.603 and p.y <= -0.479:
			return 3
	return -1

func activate(target: int) -> void:
	match target:
		0, 1: select_slot(target)
		2: advance()
		3: toggle_h()

func screen_zone(p: Vector2) -> int:
	return zone(point_on_board(eyes.project_ray_origin(p), eyes.project_ray_normal(p)))

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1: select_slot(0)
			KEY_2: select_slot(1)
			KEY_ENTER, KEY_SPACE: advance()
			KEY_H: toggle_h()
			KEY_R: align_board()
	if xr_active:
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			pressed_slot = screen_zone(event.position)
			press_start = event.position
			dragged = false
		else:
			if not dragged and pressed_slot == screen_zone(event.position):
				activate(pressed_slot)
			pressed_slot = -1
	if event is InputEventMouseMotion and pressed_slot in [0, 1]:
		if event.position.distance_to(press_start) > 5.0:
			dragged = true
		if dragged:
			models[pressed_slot].rotate_y(event.relative.x * 0.012)
			models[pressed_slot].rotate_x(event.relative.y * 0.012)

func align_board() -> void:
	var facing := -eyes.global_basis.z
	facing.y = 0.0
	if facing.length_squared() < 0.01:
		return
	facing = facing.normalized()
	board.global_position = eyes.global_position + facing * absf(DECK_Z)
	board.global_basis = Basis.looking_at(facing, Vector3.UP)
	aligned = true

func add_controller(hand: StringName) -> void:
	var controller := XRController3D.new()
	controller.tracker = hand
	controller.pose = &"aim"
	origin.add_child(controller)
	controllers.append(controller)
	var ray := MeshInstance3D.new()
	var line := CylinderMesh.new()
	line.top_radius = 0.0015
	line.bottom_radius = 0.0025
	line.height = 1.8
	ray.mesh = line
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = MINT
	ray.material_override = mat
	controller.add_child(ray)
	ray.rotation.x = PI / 2.0
	ray.position.z = -0.90
	pointers.append(ray)
	controller.button_pressed.connect(hand_down.bind(controller))
	controller.button_released.connect(hand_up.bind(controller))

func hand_target(hand: XRController3D) -> int:
	return zone(point_on_board(hand.global_position, -hand.global_basis.z))

func hand_down(action: StringName, hand: XRController3D) -> void:
	match action:
		&"trigger_click": activate(hand_target(hand))
		&"grip_click":
			var target := hand_target(hand)
			if target in [0, 1]:
				grabs[hand] = target
				last_hand_basis[hand] = hand.global_basis
		&"ax_button": toggle_h()
		&"by_button": align_board()

func hand_up(action: StringName, hand: XRController3D) -> void:
	if action == &"grip_click":
		grabs.erase(hand)
		last_hand_basis.erase(hand)

func _process(_dt: float) -> void:
	if not xr_active:
		return
	if not aligned and eyes.get_viewport().get_camera_3d() != null and XRServer.get_tracker("head") != null:
		align_board()
	for i in controllers.size():
		var hand := controllers[i]
		pointers[i].visible = hand.get_is_active()
		if not hand.get_is_active():
			grabs.erase(hand)
		if grabs.has(hand):
			var delta: Basis = hand.global_basis * last_hand_basis[hand].inverse()
			var model: Node3D = models[grabs[hand]]
			model.global_basis = (delta * model.global_basis).orthonormalized().scaled(Vector3.ONE * 0.91)
			last_hand_basis[hand] = hand.global_basis
