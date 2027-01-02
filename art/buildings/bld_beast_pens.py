from kit import *
from dke_claw import *

K = Kit("dark-eldar", "bld_beast_pens")
S_ = 5.67 / 5.23
claw_materials(K, S_)
for M in radial(8):
    with K.at(M, T(4.72 - .56 * S_, 0, 0), rz(180), scale(S_)):
        claw(K, shaft=False, lod=2)
K.finish(tris=(2000, 45000))
