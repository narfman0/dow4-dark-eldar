from kit import *
from common_dark_eldar import *
from dke_post import post, post_materials, ring_tier1, ring_faces

K = Kit("dark-eldar", "bld_listening_post")
post_materials(K)
post(K, 1)
with K.at(T(0, 0, .15), scale(.80, .80, .94)):                 # the collar is smaller before it carries guns
    ring_tier1(K)
    ring_faces(K, vents=False)
K.finish()
