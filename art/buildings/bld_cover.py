from kit import *
from dke_claw import *

K = Kit("dark-eldar", "bld_cover")
claw_materials(K)
for y in (-2.55, .03, 2.61):
    for x, a in ((-.79, 180), (.48, 0)):
        with K.at(T(x, y, 0), rz(a)):
            claw(K, shaft=True, lod=0)
K.finish(tris=(2000, 12000))
