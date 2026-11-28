extends RefCounted
## Wave function collapse on a grid of cells.
## Every module has a weight and a socket on each side (N, E, S, W). Two cells may touch only where their
## sockets fit. Each step picks the open cell with the lowest entropy, picks one of its modules by weight, then
## removes from its neighbors (and theirs) every module that no longer fits.
## A cell's options are a bitmask: bit m set = module m is still possible (up to 62 modules).

const DIRS := [Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0)]  # N, E, S, W

var width := 0
var height := 0
var modules: Array = []             # {"sockets": [n, e, s, w], "weight": float, ...}
var fits := {}                      # "a b" -> true for every pair of sockets that may touch (both orders)
var domain := PackedInt64Array()    # per cell: bitmask of the modules still possible
var weights: Array = []             # per cell: PackedFloat64Array, one weight per module
var result := PackedInt32Array()    # the module picked for each cell, -1 while open
var steps: Array = []               # [cell, module] in the order they were picked
var noise := 0.05                   # tiny random tie breaker added to the entropy
var _allowed: Array = []            # _allowed[d][a]: bitmask of modules that may sit on side d of module a
var _entropy := PackedFloat64Array()
var _touched := PackedByteArray()   # cells next to a picked cell (the frontier)
var _state := 1


func setup(w: int, h: int, mods: Array, fit_pairs: Array, seed: int) -> void:
	width = w
	height = h
	modules = mods
	fits.clear()
	for p in fit_pairs:
		fits[p[0] + " " + p[1]] = true
		fits[p[1] + " " + p[0]] = true
	_allowed.clear()
	for d in 4:
		var row := PackedInt64Array()
		for a in mods.size():
			var mask := 0
			for b in mods.size():
				if fits.has(mods[a]["sockets"][d] + " " + mods[b]["sockets"][(d + 2) % 4]):
					mask |= 1 << b
			row.append(mask)
		_allowed.append(row)
	var ws := PackedFloat64Array()
	for m in mods:
		ws.append(m["weight"])
	domain.resize(w * h)
	domain.fill((1 << mods.size()) - 1)
	weights.clear()
	for i in w * h:
		weights.append(ws.duplicate())
	result.resize(w * h)
	result.fill(-1)
	steps.clear()
	_entropy.resize(w * h)
	_entropy.fill(-1.0)
	_touched.resize(w * h)
	_touched.fill(0)
	_state = posmod(seed, 2147483646) + 1


func rand() -> float:
	# Park-Miller, so a Python version of this solver can make the same picks
	_state = (_state * 48271) % 2147483647
	return float(_state) / 2147483647.0


func ban(cell: int, m: int) -> void:
	domain[cell] &= ~(1 << m)
	_entropy[cell] = -1.0


func ban_edges(edge_socket: String) -> void:
	# treat the map edge as a neighbor whose sockets are all edge_socket
	for y in height:
		for x in width:
			for d in 4:
				var q: Vector2i = Vector2i(x, y) + DIRS[d]
				if q.x >= 0 and q.y >= 0 and q.x < width and q.y < height:
					continue
				for m in modules.size():
					if not fits.has(modules[m]["sockets"][d] + " " + edge_socket):
						ban(y * width + x, m)


func propagate(stack: Array) -> bool:
	while not stack.is_empty():
		var c: int = stack.pop_back()
		var p := Vector2i(c % width, c / width)
		for d in 4:
			var q: Vector2i = p + DIRS[d]
			if q.x < 0 or q.y < 0 or q.x >= width or q.y >= height:
				continue
			var ok := 0                                    # everything any option of c allows on side d
			for a in modules.size():
				if domain[c] & (1 << a):
					ok |= _allowed[d][a]
			var n := q.y * width + q.x
			var keep: int = domain[n] & ok
			if keep == 0:
				return false                               # a contradiction: nothing fits here any more
			if keep != domain[n]:
				domain[n] = keep
				_entropy[n] = -1.0
				stack.append(n)
	return true


func propagate_all() -> bool:
	var all := []
	for c in width * height:
		all.append(c)
	return propagate(all)


func entropy(cell: int) -> float:
	if _entropy[cell] < 0.0:
		var total := 0.0
		var acc := 0.0
		for m in modules.size():
			if domain[cell] & (1 << m):
				var w: float = weights[cell][m]
				total += w
				acc += w * log(w)
		_entropy[cell] = maxf(0.0, log(total) - acc / total)
	return _entropy[cell]


func pick_cell() -> int:
	var best := -1
	var best_key := INF
	for frontier_only in [true, false]:
		for c in width * height:
			if result[c] >= 0 or (frontier_only and _touched[c] == 0):
				continue
			var key := entropy(c) + rand() * noise
			if key < best_key:
				best_key = key
				best = c
		if best >= 0:
			return best
	return -1


func collapse(cell: int, forced := -1) -> bool:
	var m := forced
	if m < 0:
		var total := 0.0
		for i in modules.size():
			if domain[cell] & (1 << i):
				total += weights[cell][i]
		var r := rand() * total
		for i in modules.size():
			if domain[cell] & (1 << i):
				m = i
				r -= weights[cell][i]
				if r < 0.0:
					break
	domain[cell] = 1 << m
	_entropy[cell] = 0.0
	result[cell] = m
	steps.append([cell, m])
	var p := Vector2i(cell % width, cell / width)
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var q := p + Vector2i(dx, dy)
			if q.x >= 0 and q.y >= 0 and q.x < width and q.y < height:
				_touched[q.y * width + q.x] = 1
	return propagate([cell])


func run(start: int, start_module := -1) -> bool:
	# grows outward from start: open cells next to picked ones go first, lowest entropy among them
	if not collapse(start, start_module):
		return false
	while true:
		var c := pick_cell()
		if c < 0:
			return true
		if not collapse(c):
			return false
	return true
