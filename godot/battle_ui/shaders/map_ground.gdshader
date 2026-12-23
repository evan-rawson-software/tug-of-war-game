// The minimap's ground, painted once for each photograph (map_pictures.gd): the battlefield from above laid turned under the map
// and redrawn in flat dabs of colour with clean edges (a Kuwahara filter), so it reads as a painted map at a few pixels a
// metre and not as a shrunken photograph; brighter, its grass calmer than its road, and shaded toward the frame.
shader_type canvas_item;

uniform sampler2D photo : filter_linear;
uniform vec2 px = vec2(260.0, 180.0);       // the map's size
uniform vec2 to_x = vec2(1.0, 0.0);         // photo place = px.x * to_x + px.y * to_y + to_0
uniform vec2 to_y = vec2(0.0, 1.0);
uniform vec2 to_0 = vec2(0.0);
uniform float dab = 1.5;                    // half a dab, in the map's pixels
uniform bool lit = false;                   // there is a photograph

vec3 seen(vec2 p) {
	return texture(photo, clamp(to_0 + to_x * p.x + to_y * p.y, 0.002, 0.998)).rgb;
}

void fragment() {
	vec2 p = UV * px;
	vec3 c = vec3(0.10, 0.17, 0.03);
	if (lit) {
		float calm = 1e9;
		for (int k = 0; k < 4; k++) {           // the calmest of the four squares that meet here gives the colour
			vec2 way = vec2(k % 2 == 0 ? -1.0 : 1.0, k < 2 ? -1.0 : 1.0);
			vec3 sum = vec3(0.0); vec3 sq = vec3(0.0);
			for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) {
				vec3 s = seen(p + way * vec2(float(i), float(j)) / 3.0 * dab * 1.6);
				sum += s; sq += s * s;
			}
			sum /= 16.0;
			vec3 v = abs(sq / 16.0 - sum * sum);
			float spread = v.r + v.g + v.b;
			if (spread < calm) { calm = spread; c = sum; }
		}
		vec3 near = (seen(p) * 2.0 + seen(p + vec2(0.5, 0.0)) + seen(p - vec2(0.5, 0.0)) + seen(p + vec2(0.0, 0.5)) + seen(p - vec2(0.0, 0.5))) / 6.0;
		c = mix(c, near, 0.35);
	}
	// daylight: the shadows open up, the grass steps back behind the road and the armies
	c = pow(c, vec3(0.86));
	c = c * 2.35 / (1.0 + 1.6 * c);
	c = mix(c, c * c * (3.0 - 2.0 * c), 0.45);
	float green = clamp((c.g - max(c.r, c.b)) * 5.0, 0.0, 1.0);
	float l = dot(c, vec3(0.3, 0.59, 0.11));
	c = max(mix(vec3(l), c, mix(1.45, 1.0, green)), vec3(0.0)) * mix(vec3(1.08, 1.0, 0.9), vec3(0.92, 0.9, 0.8), green);
	// the frame's shade
	vec2 e = min(p, px - p) / min(px.x, px.y);
	c *= mix(0.45, 1.0, smoothstep(0.0, 0.11, min(e.x, e.y))) * mix(0.86, 1.0, smoothstep(0.0, 0.3, min(e.x, e.y)));
	COLOR = vec4(c, 1.0);
}
