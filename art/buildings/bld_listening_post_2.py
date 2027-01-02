from kit import *
from common_dark_eldar import *
from dke_post import post, post_materials, ring_tier1, ring_faces, guns

K = Kit("dark-eldar", "bld_listening_post_2")
post_materials(K)
post(K, 2)
with K.on("lp_aim_horiz"):
    ring_tier1(K)
    ring_faces(K, vents=True)
    guns(K)
K.finish()
