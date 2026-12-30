#!/usr/bin/env python3
"""Makes shaders/toon_sky_card.gdshader (a flat picture of the drawn sky, for phones) from shaders/toon_sky.gdshader."""
import os,re
d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../shaders/')
c=open(d+'toon_sky.gdshader').read()
c=c.replace('shader_type sky;','// The drawn sky painted once on a picture, for phones. Made from toon_sky.gdshader by tools/android/sky_card.py.\nshader_type canvas_item;\nrender_mode unshaded;\nuniform vec3 sun_dir = vec3(0.0, 1.0, 0.0);')
names=['top','middle','low','cloud','cloud_shade']
c=c.replace('void sky() {\n','''vec3 lin(vec3 s) { return mix(s / 12.92, pow((s + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), s)); }

void fragment() {
	float up = (0.5 - UV.y) * PI;
	float round_ = (UV.x - 0.5) * TAU;
	vec3 dir = vec3(sin(round_) * cos(up), sin(up), -cos(round_) * cos(up));
''')
h,b=c.split('void fragment() {\n')
for n in names: b=re.sub(r'\b%s\b'%n,'lin(%s)'%n,b)
c=h+'void fragment() {\n'+b
c=c.replace('EYEDIR','dir').replace('LIGHT0_DIRECTION','sun_dir').replace('TIME','0.0').replace('LIGHT0_ENABLED && !AT_CUBEMAP_PASS','true')
c=c.replace('	COLOR = c;','	COLOR = vec4(mix(c * 12.92, pow(max(c, vec3(0.0031308)), vec3(1.0 / 2.4)) * 1.055 - 0.055, step(vec3(0.0031308), c)), 1.0);')
open(d+'toon_sky_card.gdshader','w').write(c)
