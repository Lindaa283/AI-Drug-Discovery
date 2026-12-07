extends SceneTree
var failures := 0

func _initialize():
	call_deferred("run_checks")

func expect(value: bool, message: String):
	if not value:
		printerr(message)
		failures += 1

func run_checks():
	var lab = load("res://lab.tscn").instantiate()
	root.add_child(lab)
	await process_frame
	expect(lab.rounds.size() == 4, "Expected four cases")
	for i in 4:
		expect(lab.round_id == i, "Case order")
		expect(lab.models.size() == 2, "Two molecular models")
		for model in lab.models:
			expect(model.get_child_count() >= 10, "Atoms and bonds rendered")
		lab.toggle_h()
		expect(lab.models[0].hydrogen_parts[0].visible == lab.show_h, "Hydrogen toggle")
		var slot: int = lab.correct_slot if i % 2 == 0 else 1 - lab.correct_slot
		var point := Vector3(-lab.SLOT_X if slot == 0 else lab.SLOT_X, 0, 0)
		var ray_dir: Vector3 = (lab.board.to_global(point) - lab.eyes.global_position).normalized()
		var hit: int = lab.zone(lab.point_on_board(lab.eyes.global_position, ray_dir))
		expect(hit == slot, "Ray selection")
		lab.activate(hit)
		expect(lab.locked and not lab.feedback.text.is_empty(), "Selection reveals explanation")
		var tally: int = lab.score
		lab.activate(hit)
		expect(lab.score == tally, "Answer counted only once")
		lab.activate(lab.zone(Vector3(0, -0.43, 0)))
		await process_frame
	expect(lab.finished and lab.score == 2, "Mixed-answer result should be 2 / 4")
	lab.advance()
	expect(not lab.finished and not lab.locked and lab.score == 0 and lab.round_id == 0, "Replay resets the session")
	print("Game checks: ", failures, " failure(s)")
	lab.queue_free()
	await process_frame
	quit(1 if failures else 0)
