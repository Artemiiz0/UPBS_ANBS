#!/usr/bin/env python3
"""Independent XML/geometry check, not a substitute for ROS check_urdf."""
from pathlib import Path
import math
import sys
import xml.etree.ElementTree as ET

path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'uav_control/urdf/my_robot.urdf'
root=ET.parse(path).getroot()
def vec(text): return tuple(map(float,text.split()))
def eq(a,b):
    if isinstance(a,tuple): return len(a)==len(b) and all(eq(x,y) for x,y in zip(a,b))
    return math.isclose(a,b,abs_tol=1e-10)
links={e.get('name'):e for e in root.findall('link')}
joints={e.get('name'):e for e in root.findall('joint')}
assert root.tag=='robot' and len(links)==len(root.findall('link'))==5
assert len(joints)==len(root.findall('joint'))==4
expected={'left_wheel':(-.09,.145,0),'right_wheel':(-.09,-.145,0),'caster':(.09,0,-.04),'sensor':(.09,-.06,.06)}
assert set(links)=={'base_link',*expected}
assert {j.find('child').get('link') for j in joints.values()}==set(expected)
print('PASS: XML, 5 unique links, 4 unique joints, one tree rooted at base_link')
for j in joints.values():
    child=j.find('child').get('link'); assert j.find('parent').get('link')=='base_link'
    assert eq(vec(j.find('origin').get('xyz')),expected[child])
    assert eq(vec(j.find('origin').get('rpy')),(0,0,0))
    if child.endswith('_wheel'):
        assert j.get('type')=='continuous' and eq(vec(j.find('axis').get('xyz')),(0,1,0))
    else: assert j.get('type')=='fixed'
    print(f'PASS: {child}: {expected[child]}, {j.get("type")}')
for tag in ('visual','collision'):
    for name,l in links.items():
        part=l.find(tag); assert eq(vec(part.find('origin').get('xyz')),(0,0,0))
        g=part.find('geometry')[0]
        if name=='base_link': assert g.tag=='box' and eq(vec(g.get('size')),(.36,.24,.08))
        elif name.endswith('_wheel'):
            assert g.tag=='cylinder' and eq(float(g.get('radius')),.07) and eq(float(g.get('length')),.03)
            assert eq(vec(part.find('origin').get('rpy')),(math.pi/2,0,0))
        elif name=='caster': assert g.tag=='sphere' and eq(float(g.get('radius')),.03)
        else: assert g.tag=='cylinder' and eq(float(g.get('radius')),.03) and eq(float(g.get('length')),.04) and eq(vec(part.find('origin').get('rpy')),(0,0,0))
        if name in ('base_link','caster'): assert eq(vec(part.find('origin').get('rpy')),(0,0,0))
print('PASS: dimensions and visual/collision orientation')
assert eq(.145-.03/2-.24/2,.01)
assert eq(-.04-.03,-.07)
assert eq(.06-.04/2,.08/2)
print('PASS: wheel clearance 0.010 m; wheel/caster bottom -0.070 m; sensor bottom 0.040 m')
print('All independent model checks passed. ROS check_urdf and RViz2 not run by this script.')
