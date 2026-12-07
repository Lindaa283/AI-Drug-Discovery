extends Node3D
## Rotation pivot for a model whose atom positions are in angstroms.
const SCALE_FACTOR := 0.115
const ATOM_COLOR := {"C": Color("#6995ae"), "O": Color("#fa775a"), "H": Color("#dce4df")}
const ATOM_RADII := {"C": 0.048, "O": 0.051, "H": 0.025}
var hydrogen_parts: Array[MeshInstance3D] = []

func build(model: Dictionary) -> void:
	var coords: Array[Vector3] = []
	var symbols: Array[String] = []
	for atom in model.atoms:
		var atom_position := Vector3(atom[1], atom[2], atom[3]) * SCALE_FACTOR
		coords.append(atom_position)
		symbols.append(atom[0])
		var sphere := SphereMesh.new()
		sphere.radius = ATOM_RADII[atom[0]]
		sphere.height = sphere.radius * 2.0
		sphere.radial_segments = 24
		sphere.rings = 12
		var ball := part(sphere, ATOM_COLOR[atom[0]])
		ball.position = atom_position
		if atom[0] == "H":
			hydrogen_parts.append(ball)
	for bond in model.bonds:
		var a: Vector3 = coords[bond[0]]
		var b: Vector3 = coords[bond[1]]
		var is_hydrogen := symbols[bond[0]] == "H" or symbols[bond[1]] == "H"
		if bond[2] == 2:
			var side := (b - a).normalized().cross(Vector3.BACK)
			if side.length_squared() < 0.01:
				side = (b - a).normalized().cross(Vector3.UP)
			side = side.normalized() * 0.012
			stick(a - side, b - side, 0.007)
			stick(a + side, b + side, 0.007)
		else:
			var link := stick(a, b, 0.006 if is_hydrogen else 0.012)
			if is_hydrogen:
				hydrogen_parts.append(link)
	set_hydrogen(false)

func part(mesh: Mesh, color: Color) -> MeshInstance3D:
	var display := MeshInstance3D.new()
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.36
	display.mesh = mesh
	display.material_override = material
	add_child(display)
	return display

func stick(a: Vector3, b: Vector3, radius: float) -> MeshInstance3D:
	var rod := CylinderMesh.new()
	rod.top_radius = radius
	rod.bottom_radius = radius
	rod.height = a.distance_to(b)
	rod.radial_segments = 12
	var result := part(rod, Color("#8ba0a2"))
	result.position = (a + b) / 2.0
	result.quaternion = Quaternion(Vector3.UP, (b - a).normalized())
	return result

func set_hydrogen(visible_h: bool) -> void:
	for node in hydrogen_parts:
		node.visible = visible_h
