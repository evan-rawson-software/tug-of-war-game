#include "res://godot/ink/shaders/ink_head.gdshaderinc"
#ifdef BUILDING
uniform sampler2D shd : filter_nearest, repeat_disable; // its depth as the sun sees it (strokes: tools/blender/ink/ink_build.py), for flat black shadow shapes
uniform int turn = 0;                                   // how many quarter turns clockwise it stands in: the sun stays where it is (the picture holds turns 0 and 1 in red and green on its left half, 2 and 3 on its right, so that it can be compressed as two single channels)
uniform vec4 sun_box = vec4(0.0, 0.95, 0.0, 4.7);        // the middle of that picture in the build's space, and its width
#define KSA vec3(-0.69311, 0.72083, 0.0)
#define KSB vec3(0.50198, 0.48267, 0.71767)
#define KSL vec3(-0.51732, -0.49742, 0.69639)
vec2 turned(vec2 p) { return turn == 1 ? vec2(p.y, -p.x) : turn == 2 ? -p : turn == 3 ? vec2(-p.y, p.x) : p; }
float sh1(vec2 g, float d) { vec2 q = texture(shd, vec2(g.x + 0.5 + float(turn / 2) * 512.0, g.y + 0.5) / vec2(1024.0, 512.0)).rg; float z = turn % 2 == 0 ? q.r : q.g; return step(d, ((z * 255.0 - 1.0) / 254.0 - 0.5) * 1.2 * sun_box.w) * step(0.002, z); }
float shade(vec3 p, vec3 n) {
	vec3 b = vec3(p.x, -p.z, p.y) + vec3(n.x, -n.z, n.y) * 0.022 - vec3(sun_box.x, -sun_box.z, sun_box.y); b.xy = turned(b.xy);
	vec2 g = (vec2(dot(b, KSA), dot(b, KSB)) / sun_box.w + 0.5) * 512.0 - 0.5; vec2 i = floor(g); vec2 f = g - i; float d = dot(b, KSL) + 0.030;
	return mix(mix(sh1(i, d), sh1(i + vec2(1.0, 0.0), d), f.x), mix(sh1(i + vec2(0.0, 1.0), d), sh1(i + vec2(1.0, 1.0), d), f.x), f.y);
}
varying vec3 vO;
varying float vT;   // 1: the side's own cloth or field
#endif
float stp(float e, float x) { float w = clamp(fwidth(x) * 0.7, 0.0005, 0.05); return smoothstep(e - w, e + w, x); }

void vertex() {
	float t = ink_time(TIME);
	vP = CUSTOM0.xyz; vC = COLOR; vPl = ink_slot(UV.x);
#ifdef BUILDING
	vP = VERTEX; vO = NORMAL; vT = step(33.0, vPl); vPl = ink_plain(vPl);
#endif
	VERTEX = ink_move(VERTEX, vP, floor(vPl), COLOR, t, 1.0);
	vW = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; vN = normalize(mat3(MODEL_MATRIX) * NORMAL);
}

void fragment() {
	float time = ink_time(TIME); float p = floor(vPl); float f = vC.a; float ao = vC.r;
	if (fx.z > 0.5 && mod(floor(FRAGCOORD.x) + floor(FRAGCOORD.y), 2.0) < 1.0) discard;
	float burn; if (ink_gone(vP, burn)) discard;
	if (ink_torn(p, f, vP, 1.05)) discard;
	vec3 N = normalize(vN); if (!FRONT_FACING) N = -N;
	vec3 Vd = normalize(CAMERA_POSITION_WORLD - vW);
	vec3 L = normalize(vec3(-0.52, 0.70, 0.50)); vec3 B = normalize(vec3(0.80, 0.10, -0.42)); vec3 R = reflect(-Vd, N);
#ifdef BUILDING
	vec3 No = normalize(vO); if (!FRONT_FACING) No = -No;
	float cs = stp(0.5, shade(vP, No)); vec2 nt = turned(vec2(No.x, -No.z)); float dl = dot(vec3(nt.x, No.y, -nt.y), L); float k = dl * 0.5 + 0.5 + (ao - 0.66) * 0.12;
#else
	float dl = dot(N, L); float k = dl * 0.5 + 0.5 + (ao - 0.80) * 0.34;
#endif
	float fr = 1.0 - max(dot(N, Vd), 0.0);
	bool cloth = isP(p, 3.0) || isP(p, 4.0) || isP(p, 23.0) || isP(p, 24.0);
	float lit = stp(0.60, k); float mid = stp(0.34, k);
	vec3 hi = CREAM; vec3 md = vec3(0.690, 0.655, 0.735); vec3 lo = INK; bool shiny = false; bool glowy = false;
#ifdef BUILDING
	if (isP(p, 13.0)) mid = stp(0.40, k);
#endif
	vec3 tm = team; vec3 tmD = teamD; vec3 tmK = teamK;
#ifdef BUILDING
	// the side's colour is on the plinth's edge and on one banner, the rest is the faction's
	if (vT < 0.5 && (isP(p, 13.0) ? vP.y > 0.03 : team_cloth < 0.5)) { tm = fac; tmD = facD; tmK = facK; }
#endif
	bool gold = p > 31.5; vec3 mD = gold ? GOLD_D : metD; vec3 mH = gold ? GOLD_H : metH;   // slot 32: gold whatever the rarity (building_trim.gd)
	if (gold) { hi = GOLD; md = mix(GOLD, GOLD_D, 0.55); lo = GOLD_D * 0.45; shiny = true; }
	else if (p > 15.5) { int s = int(p) - 16; hi = pal[s]; md = pal[s + 16]; lo = pal[s + 32]; shiny = isP(p, 22.0) || isP(p, 27.0); }
	else if (isP(p, 0.0)) { hi = vec3(0.24, 0.22, 0.34); md = INK; lo = INK; lit = stp(0.80, k); }
	else if (isP(p, 2.0)) { hi = met; md = mix(met, metD, 0.55); lo = metD * 0.45; shiny = true; }
	else if (isP(p, 3.0) || isP(p, 13.0)) { hi = tm; md = tmD; lo = tmK; }
	else if (isP(p, 4.0)) { hi = mix(tmD, tm, 0.30); md = tmD * 0.80; lo = tmK * 0.8; }
	else if (isP(p, 7.0)) { hi = vec3(0.50, 0.47, 0.60); md = vec3(0.31, 0.28, 0.41); lo = INK; mid = stp(0.30, k); }
	else if (isP(p, 9.0)) { hi = vec3(0.93, 0.95, 0.97); md = vec3(0.60, 0.64, 0.74); lo = vec3(0.30, 0.31, 0.42); shiny = true; }
	else if (isP(p, 10.0)) { hi = CREAM; md = vec3(0.82, 0.77, 0.78); lo = vec3(0.45, 0.40, 0.50); }
	else if (isP(p, 11.0)) { hi = vec3(0.42, 0.27, 0.22); md = vec3(0.24, 0.15, 0.16); lo = INK; }
	bool metal = isP(p, 2.0) || gold;
	vec3 hh = metal ? mH : mix(hi, vec3(1.0), 0.55);
	// the hatching: a few pen strokes where light turns to shadow
	float hc = dot(vP, vec3(38.0, 46.0, -21.0)); float hw = clamp(1.3 - fwidth(hc) * 4.0, 0.0, 1.0);
	vec3 c = mix(lo, mix(md, hi, lit), mid);
	if (!isP(p, 0.0) && !isP(p, 9.0)) c = mix(c, mix(lo, md, 0.15), (1.0 - stp(0.42 * (1.0 - smoothstep(0.37, 0.53, k)), abs(fract(hc) - 0.5) * 2.0)) * mid * (1.0 - lit) * hw);
	if (shiny) {
		float y = R.y + R.x * -0.25; vec3 ch = mix(hh, hi, 1.0 - stp(metal ? 0.86 : 0.62, y)); ch = mix(metal ? mD : md, ch, 1.0 - stp(-0.16, y) * (1.0 - stp(0.10, y))); c = mix(c, ch, mid);
		c = mix(c, metal ? mH : vec3(1.0), stp(0.93, dot(N, normalize(L + Vd))) * mid);
	}
	if (isP(p, 8.0)) { c = mix(el, elH, stp(0.42, f)); if (isE(4.0) && f < 0.42) c = vec3(0.85, 0.35, 1.0); glowy = true; }
#ifdef BUILDING
	c = mix(c, isP(p, 1.0) ? vec3(0.255, 0.215, 0.36) : isP(p, 13.0) || cloth && p < 5.0 ? mix(tmK, INK, 0.15) : isP(p, 7.0) ? vec3(0.17, 0.145, 0.25) : p > 15.5 ? lo : c * 0.42, isP(p, 0.0) || isP(p, 8.0) || isP(p, 10.0) ? 0.0 : cs);
#endif
	// hem lines: one for silver, a broad band and a line for gold
	if (isP(p, 3.0) && f > 0.5 && rar > 0.5) {
		float w = rar > 1.5 ? 0.085 : 0.03; float b = stp(0.93 - w, f) * (1.0 - stp(0.945, f)); if (rar > 1.5) b = max(b, stp(0.80, f) * (1.0 - stp(0.815, f)));
		c = mix(c, rol > 1.75 ? foil(floor((vP.y * 1.5 + vP.x * 2.0 + vP.z - time * 0.35) * 8.0) / 8.0) : mix(metD, met, mid * lit), b);
	}
#ifdef BUILDING
	if (isP(p, 14.0)) { c = isP(p, 1.0) ? INK : INK; if (lev > 0.5 && (f < 0.42 || lev > 1.5)) c = isE(4.0) ? vec3(0.80, 0.34, 1.0) : isE(5.0) ? vec3(1.0, 0.76, 0.22) : el; }
	if (isP(p, 15.0)) { // what lies on the roofs: snow, or whatever the element makes of it
		hi = pal[15]; md = pal[31]; lo = pal[47];
		if (lev > 0.5 || !isE(1.0)) {
			if (isE(0.0)) { hi = vec3(0.27, 0.19, 0.22); md = vec3(0.17, 0.12, 0.17); lo = INK; } else if (isE(1.0)) { hi = vec3(0.95, 1.0, 1.0); md = vec3(0.62, 0.90, 0.98); lo = mix(elD, INK, 0.25); }
			else if (isE(2.0)) { hi = vec3(0.93, 0.92, 1.0); md = vec3(0.74, 0.71, 0.98); lo = mix(elD, INK, 0.35); } else if (isE(3.0)) { hi = vec3(0.60, 0.76, 0.28); md = vec3(0.34, 0.47, 0.18); lo = vec3(0.16, 0.20, 0.12); }
			else if (isE(4.0)) { hi = vec3(0.27, 0.15, 0.38); md = INK; lo = INK; } else if (isE(5.0)) { hi = vec3(1.0, 0.91, 0.58); md = vec3(0.93, 0.68, 0.24); lo = elD * 0.7; } else { hi = vec3(0.80, 1.0, 0.92); md = vec3(0.45, 0.72, 1.0); lo = vec3(0.36, 0.30, 0.75); }
		} else { hi = vec3(0.985, 0.98, 0.96); md = vec3(0.72, 0.76, 0.90); lo = vec3(0.36, 0.36, 0.56); }
		c = mix(lo, mix(md, hi, stp(0.56, k) * (1.0 - cs)), stp(0.30, k)); if (isE(0.0)) { float cr = abs(vnoise(vP * 15.0) - 0.5); if (cr < 0.05) c = el; }
	}
#endif
	if (isP(p, 5.0) || isP(p, 12.0) || isP(p, 6.0)) {
		bool dark = isP(p, 6.0);
		if (isE(0.0)) { float w = f + (vnoise(vP * 8.0 + vec3(0.0, -time * 2.0, 0.0)) - 0.5) * 0.34; c = w > 0.66 ? elH : w > 0.40 ? vec3(1.0, 0.74, 0.16) : w > 0.14 ? el : elD; glowy = true;
			if (dark) { float cr = abs(vnoise(vP * 13.0) - 0.5); c = cr < 0.045 ? el : mix(INK, vec3(0.30, 0.18, 0.20), lit); } }
		else if (isE(1.0)) { c = dark ? el : elH; if (k < 0.52) c = dark ? mix(el, elD, 0.6) : mix(elH, el, 0.7); if (k < 0.32) c = dark ? elD * 0.75 : elD; if (f < 0.10) c = dark ? elD * 0.8 : elD; if (!dark && f > 0.82) c = vec3(1.0); }
#ifdef BUILDING
		else if (isE(2.0)) { c = f > 0.42 ? elH : f > 0.17 ? vec3(0.62, 0.57, 1.0) : elD; glowy = true; if (dark) { c = mix(vec3(0.36, 0.16, 0.12), mix(vec3(0.72, 0.36, 0.20), vec3(0.96, 0.62, 0.38), lit), mid); glowy = false; } }
#else
		else if (isE(2.0)) { c = f > 0.60 ? elH : f > 0.26 ? vec3(0.62, 0.57, 1.0) : elD; glowy = true; if (dark) { c = mix(vec3(0.36, 0.16, 0.12), mix(vec3(0.72, 0.36, 0.20), vec3(0.96, 0.62, 0.38), lit), mid); glowy = false; } }
#endif
		else if (isE(3.0)) {
			c = mix(vec3(0.20, 0.13, 0.12), mix(vec3(0.52, 0.36, 0.24), vec3(0.80, 0.60, 0.38), lit), stp(0.40, k)); if (vC.b > 0.55) c = mix(vec3(0.13, 0.11, 0.14), mix(vec3(0.33, 0.27, 0.27), vec3(0.55, 0.46, 0.41), lit), stp(0.40, k));
			float mo = N.y + vnoise(vP * 9.0) * 0.55; c = mix(c, mix(vec3(0.27, 0.38, 0.14), vec3(0.55, 0.72, 0.24), lit), stp(0.93, mo));
			float n = vnoise(vP * 7.0 + 3.0); float cr = abs(n - 0.5) * length(dFdx(vP) + dFdy(vP)) / max(length(vec2(dFdx(n), dFdy(n))), 0.0001); if (lev > 0.5 && cr < 0.0035 + 0.0025 * lev && vnoise(vP * 3.3 + 8.0) > 0.62 - 0.10 * lev) c = vec3(1.0, 0.76, 0.26);
		}
		else if (isE(4.0)) { c = f < 0.20 ? el : f < 0.34 ? elD : INK; if (dark) c = mix(INK, vec3(0.23, 0.12, 0.34), lit); c = mix(c, elH, stp(0.72, fr) * stp(0.2, dl) * 0.9); }
		else if (isE(5.0)) { c = f > 0.34 ? elH : vec3(1.0, 0.80, 0.30); if (f < 0.12) c = elD; glowy = true; if (dark) { c = mix(elD * 0.6, mix(elD, vec3(1.0, 0.84, 0.42), lit), mid); glowy = false; } }
		else { float h = dot(N, vec3(0.45, 0.35, 0.2)) + vP.y * 0.55 + vP.x * 0.35 + time * 0.10; c = prism(floor(h * 10.0) / 10.0); c = mix(c, vec3(0.23, 0.20, 0.58), (1.0 - stp(0.33, k)) * 0.75); if (f > 0.80) c = vec3(1.0); }
	}
	bool elem = isP(p, 5.0) || isP(p, 12.0) || isP(p, 6.0);
#ifndef BUILDING
	// light the element throws on him: a hard rim from behind on the shadow side, and from the ground once it has transformed him
	float rim = stp(0.80 - 0.13 * lev, fr + 0.35 * max(dot(N, B), 0.0) - 0.12) * stp(0.12, dot(N, B)); if (!elem && !glowy) c = mix(c, mix(el, elH, 0.25), rim * (isE(4.0) ? 0.85 : 1.0));
	if (!elem && !glowy && !cloth && lev > 1.5) c = mix(c, el, stp(0.46, -N.y + 0.10 * ao) * step(vP.y, 0.75) * 0.9);
#endif
	bool plain = isP(p, 0.0) || isP(p, 7.0) || isP(p, 14.0) || isP(p, 15.0);
	// the finish. Worn: faded, dry-brush scratches. Flawless: pearl foil in hard bands
	if (rol < 0.5 && !elem && !glowy) {
		float g = dot(c, vec3(0.3, 0.55, 0.15)); c = mix(c, vec3(g) * vec3(0.92, 0.86, 0.76) + vec3(0.05, 0.045, 0.04), 0.36);
		float sc = vnoise(vec3(dot(vP, vec3(46.0, 30.0, 26.0)), dot(vP, vec3(-3.0, 3.0, 5.0)), 2.0)); float wh = vnoise(vP * 3.7 + 9.0);
#ifdef BUILDING
		if (!plain && !cloth) c = mix(c, vec3(0.22, 0.18, 0.20), stp(0.93 - 0.21 * smoothstep(0.45, 0.75, wh), sc));
#else
		if (!plain && !cloth) c = mix(c, vec3(0.22, 0.18, 0.20), stp(0.90 - 0.26 * smoothstep(0.45, 0.75, wh), sc));
#endif
		if (!isP(p, 0.0)) c = mix(c, c * vec3(0.55, 0.47, 0.42), stp(0.60, vnoise(vP * vec3(7.0, 4.0, 7.0)) * 0.6 + 0.62 * (1.0 - smoothstep(0.0, 0.60, vP.y))));
	}
	if (rol > 1.75 && !elem && !glowy && !isP(p, 0.0) && !isP(p, 11.0)) {
		float h = dot(N, vec3(0.8, 0.5, 0.3)) * 0.8 + vP.y * 0.8 - vP.x * 0.5 + time * 0.16; vec3 fo = foil(floor(h * 7.0) / 7.0); float dd = vP.x * 0.62 + vP.y + vP.z * 0.45;
#ifdef BUILDING
		dd *= 0.62;
#endif
		float sw = fract(dd * 0.62 - time * 0.14); // a streak of foil that sweeps over him
		if (shiny) c = mix(c, fo, stp(0.90, dot(N, normalize(L + Vd))) * mid);
		if (isP(p, 10.0)) c = mix(c, foil(floor((dd * 1.6 - time * 0.35) * 8.0) / 8.0), 0.9);
		c = mix(c, mix(foil(floor(sw * 48.0) / 6.0), vec3(1.0), 0.12), ((cloth || isP(p, 13.0)) ? stp(0.835, sw) * (1.0 - stp(0.86, sw)) : (plain ? 0.0 : stp(0.765, sw) * (1.0 - stp(0.825, sw)) + stp(0.845, sw) * (1.0 - stp(0.86, sw)))) * max(mid, 0.35) * 0.95);
	}
	if (glowy) c = mix(c, vec3(1.0), 0.35 * fx.w);
	c = mix(c, mix(vec3(0.25, 0.55, 0.82), vec3(0.86, 0.97, 1.0), mix(mid * 0.5, 1.0, lit * mid)), fx.y * 0.62);   // frozen: two steps of ice over it
	c = mix(c, vec3(1.0, 0.93, 0.86), max(0.0, fx.x) * 0.34);                                                             // struck
#ifndef BUILDING
	if (fx.x < 0.0) c = mix(c, mix(teamK, mix(teamD, team, lit), mid), step((1.0 + fx.x) * 2.6, vP.y + 0.2 * vnoise(vP * 5.0)));   // new on the lane: a cutout in its side's colour, drawn in from the feet up (entrances.gd)
#endif
	if (burn > 0.5) c = mix(el, elH, 0.4);
	ALBEDO = ink_out(c, OUTPUT_IS_SRGB);
}
