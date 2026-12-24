// Painted light, shared by this battlefield's shaders. Every surface gives two colours, in light and in shade; the sun only chooses
// between them, through brush strokes. Places are in the battlefield's own frame: x 0 is the middle of the lane, whatever its length.
uniform sampler2D brush : filter_linear_mipmap, repeat_enable;      // r strokes along x, g round dabs, b fine bristle
uniform vec3 sun_dir = vec3(-0.6, 0.75, -0.2);
uniform vec4 lane = vec4(26.75, 5.95, 1.0, 0.0);      // half its length, half its width, wind (Calm effects: next to none), its middle's x in the world
varying vec3 wp; varying vec3 wn;                     // place and normal
varying vec4 land;                                    // the slow things, a corner at a time: x the enemy's autumn, y blue-green to olive, z broad light and dark, w cloud shade
varying vec3 c_lit; varying vec3 c_sh; varying float ndl;
vec3 lin(vec3 c) { return mix(pow((max(c, vec3(0.0)) + 0.055) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045))); }
const vec3 VIOLET = vec3(0.095, 0.074, 0.130);        // what every shadow leans to (linear)
vec3 here(vec3 v, mat4 m) { return (m * vec4(v, 1.0)).xyz - vec3(lane.w, 0.0, 0.0); }
// in vertex(): land at a place. No texture is read for it a pixel at a time
vec4 lie(vec2 p) {
	float e = smoothstep(2.0, 27.0, p.x * 26.75 / lane.x + (textureLod(brush, p * 0.021, 3.0).g - 0.5) * 14.0);
	float b = smoothstep(0.30, 0.70, textureLod(brush, p * 0.0145 + 0.61, 3.0).g);
	float c = textureLod(brush, p * 0.0125 + vec2(TIME * 0.0009 * step(0.5, lane.z), 0.21), 2.0).g * 0.68 + textureLod(brush, p * 0.055 + 0.3, 3.0).g * 0.32;
	return vec4(e, b, textureLod(brush, p * 0.031, 3.0).g, c);
}
// how much sun gets here: slow cloud shade beside the lane, never on it, and less light toward the picture's corners
float sky(vec2 p, float cloud) {
	float away = smoothstep(0.5, 5.0, max(abs(p.y) - lane.y - 1.0, abs(p.x) - lane.x - 14.0));
	float dusk = mix(1.0, 0.52, smoothstep(6.0, 22.0, max(abs(p.y) - lane.y, (abs(p.x) - lane.x) * 0.8)));
	return mix(1.0, smoothstep(0.40, 0.49, cloud), 0.62 * away) * dusk;
}
// brush strokes on any surface: x broad, y fine, 0..1
vec2 strokes(vec3 p, vec3 n, float s) {
	vec3 w = pow(abs(n), vec3(4.0)); w /= w.x + w.y + w.z;
	vec4 a = texture(brush, p.xz * s); vec4 b = texture(brush, vec2(p.x + p.z * 0.3, p.y) * s); vec4 c = texture(brush, vec2(p.z - p.x * 0.3, p.y) * s + 0.37);
	return vec2(a.g, a.b) * w.y + b.rb * w.z + c.rb * w.x;
}
// the turf's colours, light v 0..1: olive to blue-green here, dry and bronze at the enemy's end
vec3 turf(vec2 eb, float v) {
	float e = eb.x; float b = eb.y;
	vec3 lo = mix(mix(lin(vec3(0.118, 0.215, 0.220)), lin(vec3(0.180, 0.245, 0.165)), b), lin(vec3(0.270, 0.200, 0.185)), e);
	vec3 mi = mix(mix(lin(vec3(0.215, 0.360, 0.285)), lin(vec3(0.335, 0.405, 0.205)), b), lin(vec3(0.470, 0.360, 0.210)), e);
	vec3 hi = mix(mix(lin(vec3(0.430, 0.545, 0.330)), lin(vec3(0.575, 0.585, 0.300)), b), lin(vec3(0.690, 0.550, 0.300)), e);
	return v < 0.5 ? mix(lo, mi, v * 2.0) : mix(mi, hi, v * 2.0 - 1.0);
}
// the minimap photographs the field from above without a sun: there the paint shines by itself
#define ON_MAP (PROJECTION_MATRIX[3][3] > 0.5)
// Compatibility hands a painting over as it is in the file
#define PAINT(c) (OUTPUT_IS_SRGB ? lin(c) : (c))
