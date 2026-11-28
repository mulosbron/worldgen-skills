extends RefCounted
## Two wave function collapse passes for a small village.
## Pass 1, the layout: one module per 32 px cell (road pieces, house, tree, grass).
## Pass 2, the details: one module per 8 px spot (4 x 4 spots per cell). What a spot may hold depends on what
## pass 1 put around it.

const WFC := preload("res://wfc.gd")
const DIRS := ["N", "E", "S", "W"]
const SPOTS := 4          # spots per cell side in pass 2

# Pass 1 sockets. R: the road goes on. s: the side of a road. G: plain ground. D: a front door.
const LAYOUT_FITS := [["R", "R"], ["s", "G"], ["s", "s"], ["G", "G"], ["s", "D"], ["D", "R"]]


static func layout_modules() -> Array:
	var mods := []
	for k in [2, 3, 4]:                                    # roads with 2, 3 or 4 connections, no dead ends
		for combo in _combinations([0, 1, 2, 3], k):
			var straight: bool = k == 2 and (combo == [0, 2] or combo == [1, 3])
			var w: float = {2: 0.7, 3: 0.3, 4: 0.08}[k]
			if straight:
				w = 1.4
			var sockets := []
			for d in 4:
				sockets.append("R" if d in combo else "s")
			mods.append({"kind": "road", "conn": combo, "sockets": sockets, "weight": 0.3 * w})
	mods.append({"kind": "house", "conn": [], "sockets": ["G", "G", "D", "G"], "weight": 1.6})
	mods.append({"kind": "tree", "conn": [], "sockets": ["G", "G", "G", "G"], "weight": 1.4})
	mods.append({"kind": "grass", "conn": [], "sockets": ["G", "G", "G", "G"], "weight": 2.2})
	return mods


static func layout(w: int, h: int, seed: int) -> WFC:
	var mods := layout_modules()
	var house := mods.size() - 3
	for attempt in 50:                                     # a contradiction restarts with the next seed
		var wfc := WFC.new()
		wfc.setup(w, h, mods, LAYOUT_FITS, seed * 1000 + attempt)
		wfc.noise = 0.05
		for x in w:
			wfc.ban((h - 1) * w + x, house)                # a door can't face the map edge
		if not wfc.propagate_all():
			continue
		var sx := w / 2 - 1 + int(wfc.rand() * 2.0)
		var sy := h / 2 - 1 + int(wfc.rand() * 2.0)
		if wfc.run(sy * w + sx, house):                    # the first cell is a house in the middle
			wfc.set_meta("attempt", attempt)
			return wfc
	return null


# Pass 2 modules: fence pieces join left end, middle, middle, right end (so a run is at least 4 spots long),
# and no fence stands right above another (N/S socket f never touches f).
const DETAILS := [
	{"kind": "empty", "sockets": ["n", "n", "n", "n"], "weight": 2.6},
	{"kind": "fence", "sockets": ["f", "a1", "f", "n"], "weight": 1.2},
	{"kind": "fence", "sockets": ["f", "b1", "f", "a2"], "weight": 1.2},
	{"kind": "fence", "sockets": ["f", "c1", "f", "b2"], "weight": 1.2},
	{"kind": "fence", "sockets": ["f", "n", "f", "c2"], "weight": 1.2},
	{"kind": "flower", "sockets": ["n", "n", "n", "n"], "weight": 2.2},
	{"kind": "mushroom", "sockets": ["n", "n", "n", "n"], "weight": 0.1},
	{"kind": "tuft", "sockets": ["n", "n", "n", "n"], "weight": 0.15},
	{"kind": "pebble", "sockets": ["n", "n", "n", "n"], "weight": 0.18},
	{"kind": "bush", "sockets": ["n", "n", "n", "n"], "weight": 0.7},
]
const DETAIL_FITS := [["n", "n"], ["n", "f"], ["a1", "a2"], ["b1", "b2"], ["c1", "a2"], ["c1", "c2"]]


static func ground(lay: WFC) -> Array:
	# the dual grid corners of pass 1 (2 tiles per cell): true = grass, false = dirt
	var w := lay.width
	var h := lay.height
	var g := []
	for y in h * 2 + 1:
		var row := []
		row.resize(w * 2 + 1)
		row.fill(true)
		g.append(row)
	for y in h:
		for x in w:
			var m: Dictionary = lay.modules[lay.result[y * w + x]]
			if m["kind"] == "road":
				g[y * 2 + 1][x * 2 + 1] = false
				for d in m["conn"]:
					var v: Vector2i = WFC.DIRS[d]
					g[y * 2 + 1 + v.y][x * 2 + 1 + v.x] = false
			if m["kind"] == "house" and y + 1 < h and lay.modules[lay.result[(y + 1) * w + x]]["kind"] == "road":
				g[y * 2 + 2][x * 2 + 1] = false            # the front path runs up to the door
				g[y * 2 + 3][x * 2 + 1] = false
	return g


static func details(lay: WFC, seed: int) -> WFC:
	var w := lay.width * SPOTS
	var h := lay.height * SPOTS
	var g := ground(lay)
	var kind := []
	var grass := []
	for y in h:
		for x in w:
			kind.append(lay.modules[lay.result[(y / SPOTS) * lay.width + x / SPOTS]]["kind"])
			grass.append(g[y / 2 + y % 2][x / 2 + x % 2])   # each corner covers the 2 x 2 spots around it
	var near := func(y: int, x: int, what: String, r: int) -> bool:
		for yy in range(y - r, y + r + 1):
			for xx in range(x - r, x + r + 1):
				if yy >= 0 and xx >= 0 and yy < h and xx < w and kind[yy * w + xx] == what:
					return true
		return false
	var wfc := WFC.new()
	wfc.setup(w, h, DETAILS, DETAIL_FITS, seed)
	wfc.noise = 0.3
	for y in h:
		for x in w:
			var c := y * w + x
			var allowed := {0: 2.6}
			var k: String = kind[c]
			if k != "house" and k != "tree":
				if not grass[c]:
					allowed[8] = 0.18                      # pebbles only lie on dirt
				else:
					# the row right above a house or tree: its roof or crown hangs over it
					var low: bool = y + 1 < h and kind[c + w] in ["house", "tree"] and kind[c + w] != k
					var edge := false
					for v in WFC.DIRS:
						var q: Vector2i = Vector2i(x, y) + v
						if q.x >= 0 and q.y >= 0 and q.x < w and q.y < h and not grass[q.y * w + q.x]:
							edge = true
					if not low:
						allowed[7] = 1.6 if edge else 0.15      # tufts, mostly along path edges
					var dirt_below: bool = y + 1 < h and kind[c + w] not in ["house", "tree"] and not grass[c + w]
					var dirt_above: bool = y > 0 and kind[c - w] not in ["house", "tree"] and not grass[c - w]
					if (dirt_below or dirt_above) and near.call(y, x, "house", 3) and not low:
						for f in [1, 2, 3, 4]:
							allowed[f] = 1.2                  # yard fences line a road
					if near.call(y, x, "house", 1) and not low:
						allowed[5] = 2.2                      # flowers only grow near houses
					if near.call(y, x, "tree", 1) and not low:
						allowed[6] = 0.1
						allowed[9] = 0.7                      # mushrooms and bushes by the trees
			var ws: PackedFloat64Array = wfc.weights[c]
			for m in DETAILS.size():
				if allowed.has(m):
					ws[m] = allowed[m]
				else:
					wfc.ban(c, m)
			wfc.weights[c] = ws
	wfc.ban_edges("n")
	if not wfc.propagate_all():
		return null
	# grow from the grass spot nearest the first house's front door
	var first: int = lay.steps[0][0]
	var door := Vector2i((first % lay.width) * SPOTS + 2, (first / lay.width) * SPOTS + SPOTS)
	var start := -1
	var best := 1 << 30
	for c in w * h:
		if kind[c] == "house" or kind[c] == "tree" or not grass[c]:
			continue
		var d := Vector2i(c % w, c / w) - door
		if d.x * d.x + d.y * d.y < best:
			best = d.x * d.x + d.y * d.y
			start = c
	if not wfc.run(start):
		return null
	return wfc


static func _combinations(items: Array, k: int) -> Array:
	if k == 0:
		return [[]]
	var out := []
	for i in items.size():
		for rest in _combinations(items.slice(i + 1), k - 1):
			out.append([items[i]] + rest)
	return out
