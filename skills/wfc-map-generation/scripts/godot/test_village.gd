extends SceneTree
## Headless Godot 4.x verification script for wfc.gd and village.gd.
## Uses preload() rather than class_name so it runs without an editor import pass:
##   godot --headless --script res://test_village.gd

const WFC := preload("res://wfc.gd")
const Village := preload("res://village.gd")


func _init() -> void:
	var t0 := Time.get_ticks_msec()
	var houses := 0
	for seed in range(1, 201):
		var lay := Village.layout(8, 6, seed)
		assert(lay != null, "Layout failed for seed %d" % seed)
		assert(lay.get_meta("attempt") == 0, "Unexpected retry on seed %d" % seed)
		for y in 6:
			for x in 8:
				var m: Dictionary = lay.modules[lay.result[y * 8 + x]]
				if m["kind"] == "house":
					houses += 1
					assert(y < 5, "House in bottom row on seed %d" % seed)
					var below: Dictionary = lay.modules[lay.result[(y + 1) * 8 + x]]
					assert(below["kind"] == "road", "House without road below on seed %d" % seed)
				elif m["kind"] == "road":
					for d in m["conn"]:
						var q: Vector2i = Vector2i(x, y) + WFC.DIRS[d]
						if q.x >= 0 and q.y >= 0 and q.x < 8 and q.y < 6:
							var nm: Dictionary = lay.modules[lay.result[q.y * 8 + q.x]]
							var opp: int = (d + 2) % 4
							var ok: bool = (nm["kind"] == "road" and opp in nm["conn"]) or (nm["kind"] == "house" and opp == 2)
							assert(ok, "Broken road connection on seed %d" % seed)

	var counts := {}
	for seed in range(1, 13):
		var lay := Village.layout(8, 6, seed)
		var det := Village.details(lay, seed)
		assert(det != null, "Detail pass failed on seed %d" % seed)
		for m in det.result:
			var k: String = Village.DETAILS[m]["kind"]
			counts[k] = counts.get(k, 0) + 1

	var elapsed := Time.get_ticks_msec() - t0
	print("GODOT WFC TESTS PASSED in %d ms | houses=%d | details=%s" % [elapsed, houses, str(counts)])
	quit(0)
