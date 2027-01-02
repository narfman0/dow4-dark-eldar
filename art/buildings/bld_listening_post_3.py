from kit import *
from common_dark_eldar import *
from dke_post3 import *

K = Kit("dark-eldar", "bld_listening_post_3")
materials3(K)
base3(K, slats=11)
with K.on("lp_aim_horiz"):
    collar3(K)
    for m in (-1, 1):
        with K.at(scale(m, 1, 1)):
            for y, z in ((.06, 2.54), (.06, 2.08)):             # yokes to the two receivers
                K.box((1.80, y, z), (.16, .30, .26), "iron", .04)
            with K.at(T(1.86, -.14, 2.55)):
                cannon3(K)
            with K.at(T(1.86, -.14, 2.08), scale(1, 1, -1)):
                cannon3(K)
    count(K, "guns")
K.finish(tris=(2000, 40000))
