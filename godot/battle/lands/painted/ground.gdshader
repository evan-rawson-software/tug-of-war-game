// The land in one piece: the causeway's floor (bulging flagstones worn into packed earth), its lip, and the turf round it.
// UV2.x: how far outside the floor (0 or less: on it); COLOR.r wet (by the stream), g trodden, b hollow..crest.
// Texture reads a pixel: 6 on the floor, 3 to 5 on the turf, 8 at the lip.
shader_type spatial;
render_mode specular_disabled, ambient_light_disabled;
#include "res://godot/battle/lands/painted/common.gdshaderinc"
uniform sampler2D stone : source_color, filter_linear_mipmap_anisotropic, repeat_enable;    // a: how far in from the seam
uniform sampler2D stone_id : filter_nearest, repeat_enable;           // this stone: where its middle is, its luck
uniform sampler2D stone_id2 : filter_nearest, repeat_enable;          // the one across the nearest seam
uniform sampler2D earth : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grass : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec4 vc; varying float gone;
const vec2 PAVING = vec2(20.48, 10.24);
void vertex() { wp = VERTEX; wn = NORMAL; vc = COLOR; gone = UV2.x; land = lie(VERTEX.xz); }

// how a stone fares: 1 stands proud, 0 only its crown shows, below 0 gone. Whole stones are there or not, so it goes by a stone's middle:
// they last along the road's sides and round the towers, and lie worn into the earth where units fight
float stands(vec2 c, float luck) {
	float side = smoothstep(0.30, 1.02, abs(c.y) / lane.y);
	float ends = smoothstep(13.0, 5.5, length(vec2(abs(c.x) - lane.x, c.y))) * 0.9;
	float base = step(c.x, -lane.x - 3.0) * 0.55;
	float drift = 0.5 * sin(c.x * 0.83 + 2.1 * sin(c.y * 0.51 + 0.7)) * cos(c.y * 0.94 + c.x * 0.23 + 1.3);
	return clamp((max(max(side, ends), base) * 1.12 + drift * 0.42 - 0.05 - luck * 0.92) * 3.2, -1.0, 1.0);
}
void fragment() {
	vec2 p = wp.xz; vec3 n = normalize(wn); float e = land.x;
	vec2 px = dFdx(p); vec2 py = dFdy(p);
	float mid = textureGrad(brush, p * 0.16, px * 0.16, py * 0.16).g;
	float lip = gone - 0.12 + (mid - 0.5) * 0.7;
	if (abs(lip) < 1.9) lip += (textureGrad(brush, p * 0.33, px * 0.33, py * 0.33).r - 0.5) * 0.35;
	float out_ = smoothstep(-0.30, -0.12, lip);
	vec3 floor_c = vec3(0.0); vec3 tu = vec3(0.0); float str = mid;
	if (out_ < 1.0) {
		vec4 er = textureGrad(earth, p / 10.24, px / 10.24, py / 10.24); er.rgb = PAINT(er.rgb);
		vec3 ea = mix(er.rgb, lin(vec3(0.735, 0.640, 0.515)), 0.36) * mix(1.00, 0.84, land.z) * vec3(1.09, 1.02, 0.86);
		ea = mix(ea, ea * vec3(0.90, 0.84, 0.84), e * 0.6);
		vec2 suv = p / PAVING;
		vec4 st = textureGrad(stone, suv, px / PAVING, py / PAVING); st.rgb = PAINT(st.rgb);
		vec3 id = textureLod(stone_id, suv, 0.0).rgb; vec3 id2 = textureLod(stone_id2, suv, 0.0).rgb;
		float up = stands(p + (id.rg - 0.5) * 4.8, id.b);
		// the dark bed round the stones that are there, soft where the next one is gone
		float held = mix(smoothstep(0.0, 0.35, up), smoothstep(0.0, 0.35, stands(p + (id2.rg - 0.5) * 4.8, id2.b)), 0.5 * smoothstep(0.26, 0.0, st.a));
		float dust = (er.a - 0.5) * 0.5 + (mid - 0.5) * 0.34;
		float line = mix(0.80, 0.03, clamp(up, 0.0, 1.0));
		float on = smoothstep(0.05, 0.42, up) * smoothstep(line - 0.02, line + 0.05, st.a + dust * (1.0 - line * 0.2) * smoothstep(0.02, 0.3, line));
		vec3 sc = mix(st.rgb, st.rgb * vec3(1.10, 1.02, 0.88), 0.5) * vec3(0.94, 0.90, 0.80);
		sc = mix(sc, lin(vec3(0.66, 0.595, 0.515)), 0.08);
		sc = mix(sc, ea, (1.0 - up) * 0.45 * smoothstep(0.9, 0.2, st.a));
		sc = mix(sc, sc * vec3(0.92, 0.84, 0.86), e);
		// earth lies darker where a stone leans over it
		vec3 bed = ea * mix(1.0, 0.62, smoothstep(line - 0.42, line, st.a + 0.18) * held * (1.0 - on));
		bed = mix(bed, ea * vec3(0.38, 0.32, 0.38), held * held * smoothstep(-0.2, 0.7, up + held * 0.5) * (1.0 - on));
		floor_c = mix(bed, sc, on);
		// moss and grass creep in from the lip
		floor_c *= mix(vec3(1.0), mix(vec3(0.66, 0.80, 0.52), vec3(0.78, 0.68, 0.52), e), smoothstep(-1.5, -0.1, lip) * 0.75);
	}
	if (out_ > 0.0) {
		vec3 g = textureGrad(grass, p / 15.0, px / 15.0, py / 15.0).rgb; float g2 = textureGrad(grass, p / 27.0 + 0.4, px / 27.0, py / 27.0).g;
		float v = 0.36 + (g.r - 0.36) * 1.25 + (g2 - 0.5) * 0.22 + (mid - 0.5) * 0.10 + (vc.b - 0.5) * 0.75;
		float steep = smoothstep(0.80, 0.62, n.y + (mid - 0.5) * 0.14);
		tu = turf(land.xy, clamp(v, 0.0, 1.0));
		if (n.y < 0.9) {                                   // strokes down a bank's face
			vec3 w = pow(abs(n), vec3(4.0)); w /= w.x + w.y + w.z;
			vec2 a = vec2(p.x + p.y * 0.3, wp.y) * 0.17; vec2 b = vec2(p.y - p.x * 0.3, wp.y) * 0.17 + 0.37;
			str = mid * w.y + textureLod(brush, a, 1.5).r * w.z + textureLod(brush, b, 1.5).r * w.x;
		}
		vec3 soil = mix(lin(vec3(0.30, 0.235, 0.235)), lin(vec3(0.53, 0.425, 0.340)), clamp(str * 1.2 - 0.1, 0.0, 1.0));
		tu = mix(tu, soil, max(steep * 0.85, smoothstep(0.35, 0.75, vc.g + (mid - 0.5) * 0.7) * 0.8));
		vec3 mud = mix(lin(vec3(0.17, 0.175, 0.185)), lin(vec3(0.42, 0.385, 0.325)), str);
		tu = mix(tu, mud, smoothstep(0.42, 0.72, vc.r + (mid - 0.5) * 0.5));
	}
	vec3 col = mix(floor_c, tu, out_);
	// ---- light
	ndl = smoothstep(0.12, 0.82, dot(n, sun_dir) + (str - 0.5) * 0.30 * out_ + (mid - 0.5) * 0.20 * out_);
	ndl = mix(0.93, ndl, smoothstep(-0.2, 0.8, gone)) * sky(p, land.w);
	c_lit = col * mix(vec3(1.0), vec3(1.16, 1.07, 0.88), out_);
	if (ON_MAP) EMISSION += c_lit * 0.8;
	c_sh = mix(col * vec3(0.40, 0.40, 0.56) + VIOLET * 0.16, col * vec3(0.46, 0.41, 0.52) + VIOLET * 0.22, 1.0 - out_);
	ALBEDO = vec3(1.0);
}
#include "res://godot/battle/lands/painted/light.gdshaderinc"
