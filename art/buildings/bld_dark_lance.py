from kit import *
from common_dark_eldar import *
from dke_post3 import *

K = Kit("dark-eldar", "bld_dark_lance")
materials3(K)
base3(K, slats=6)
with K.on("lp_aim_horiz"):
    collar3(K)
    for m in (-1, 1):
        with K.at(scale(m, 1, 1)):
            for z in (2.18, 2.36):                              # twin struts from the mount to the gun
                K.cyl((1.70, .06, z), (2.22, .06, z), .07, "black", n=7)
            K.box((2.14, .06, 2.27), (.10, .30, .34), "iron", .03)
            with K.at(T(2.29, 0, 2.27)):
                lance(K)
    count(K, "guns")
K.finish(tris=(2000, 25000))
