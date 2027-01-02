from kit import *
from dke_claw import *

K = Kit("dark-eldar", "bld_gate")
claw_materials(K)
for x in (-2.54, .02, 2.58):
    with K.at(T(x, 0, 0), rz(90)):
        claw(K, shaft=True, lod=2)
K.finish(tris=(2000, 30000))
