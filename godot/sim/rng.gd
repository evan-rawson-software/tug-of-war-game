# Seeded random numbers (mulberry32): the same seed gives the same battle on every machine, which Echoes and co-op need.
extends RefCounted

const M32 := 0xFFFFFFFF
var a: int = 0

func _init(seed_value = 0) -> void:
	a = to_u32(seed_value)

# a number as 32 bits without a sign (cut to a whole number, then wrapped to 0..2^32-1)
static func to_u32(v) -> int:
	var f := float(v)
	if is_nan(f) or is_inf(f):
		return 0
	var m := fmod(f - fmod(f, 1.0), 4294967296.0)
	if m < 0.0:
		m += 4294967296.0
	return int(m)

# multiplies two unsigned 32-bit values, as an unsigned 32-bit result
static func imul(x: int, y: int) -> int:
	x &= M32
	y &= M32
	var lo := (x * (y & 0xFFFF)) & M32
	var hi := ((x * (y >> 16)) & 0xFFFF) << 16
	return (lo + hi) & M32

func next() -> float:
	a = (a + 0x6D2B79F5) & M32
	var t := imul(a ^ (a >> 15), 1 | a)
	t = ((t + imul(t ^ (t >> 7), 61 | t)) & M32) ^ t
	return float((t ^ (t >> 14)) & M32) / 4294967296.0
