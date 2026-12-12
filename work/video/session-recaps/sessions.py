"""Which footage each session's recap reels use. Photos are Drive listing indices (see prep.py); clips are
(file, start second, turn) where turn 2 rotates a sideways camera clip upright. Tags say what a shot shows, so the
three reel templates can ask for "a wide shot", "laptops", "someone presenting", "people", "the group photo".
"""
SESSIONS = {
 2: dict(sub="KARACHI",
   clips=dict(wide=[("vid/s2/0021.mov", 6, 2)], laptops=[("vid/s2/0018.mov", 3, 2), ("vid/s2/0093.mp4", 1, 0)], speaker=[("vid/s2/0057.mov", 8, 2)],
              people=[("vid/s2/0003.mov", 4, 2), ("vid/s2/0010.mov", 5, 2)], group=[("vid/s2/0079.mov", 3, 2)]),
   photos=dict(group=[77, 78], wide=[80, 56, 81, 74], laptops=[5, 58, 85, 87, 6], speaker=[45, 61, 51, 43], people=[11, 72, 71, 70, 64, 82, 31])),
 3: dict(sub="KARACHI",
   clips=dict(wide=[("vid/s3/0707.mp4", 10, 0), ("vid/s3/0681.mp4", 2, 0)], laptops=[("vid/s3/0675.mp4", 2, 0), ("vid/s3/0686.mp4", 2, 0)],
              speaker=[("vid/s3/0699.mp4", 2, 0), ("vid/s3/0691.mp4", 3, 0)], people=[("vid/s3/0696.mp4", 12, 0), ("vid/s3/0678.mp4", 2, 0)], group=[]),
   photos=dict(group=[629, 623], wide=[551, 557, 310, 304], laptops=[286, 292, 340, 364, 376, 400, 328], speaker=[485, 491, 503, 515, 605],
               people=[220, 226, 346, 437, 641, 533, 352])),
 4: dict(sub="KARACHI",
   clips=dict(wide=[("vid/s4/0903.mp4", 2, 0), ("vid/s4/0942.mp4", 5, 0)], laptops=[("vid/s4/0913.mp4", 3, 0), ("vid/s4/0910.mp4", 3, 0)],
              speaker=[("vid/s4/0939.mp4", 4, 0), ("vid/s4/0945.mp4", 10, 0)], people=[("vid/s4/0932.mp4", 10, 0), ("vid/s4/0953.mp4", 1, 0)], group=[]),
   photos=dict(group=[865, 877], wide=[838, 796, 835, 799], laptops=[808, 814, 811], speaker=[787, 790, 784, 802], people=[829, 850, 853, 847, 826, 832, 841])),
 5: dict(sub="AT COLABS, KARACHI",
   clips=dict(wide=[("hd/IMG_8962.MOV", 0.5, 0), ("hd/IMG_8962.MOV", 20, 0)], laptops=[("s5v/v05.mp4", 2.4, 0), ("s5v/v19.mp4", 3.6, 0)],
              speaker=[("s5v/v09.mp4", 2.4, 0)], people=[("s5v/v25.mp4", 5.6, 0), ("s5v/v01.mp4", 8.6, 0)], group=[]),
   photos=dict(group=["s5p/p02", "s5p/p00"], wide=["s5p/p17", "s5p/p18", "s5p/p15"], laptops=[], speaker=["s5p/p14", "s5p/p20", "s5p/p22", "s5p/p24", "s5p/p19"],
               people=["s5p/p01", "s5p/p05", "s5p/p08", "s5p/p11", "s5p/p13", "s5p/p06", "s5p/p09"])),
 6: dict(sub="BEYOND CHATGPT · UNIVERSITY WORKSHOP", dark=True,
   clips=dict(wide=[("vid/s6/2557.mov", 16, 0), ("vid/s6/2563.mov", 5, 0)], laptops=[("vid/s6/2569.mov", 4, 0), ("vid/s6/2599.mov", 3, 0)],
              speaker=[("vid/s6/2579.mov", 1, 0), ("vid/s6/2589.mov", 1, 0)], people=[("vid/s6/2560.mov", 3, 0), ("vid/s6/2607.mov", 5, 0)], group=[]),
   photos=dict(group=[1660, 1666], wide=[992, 1022, 1672, 1046], laptops=[1064, 1076, 1106, 1450, 1094], speaker=[1028, 1142, 1576, 1510, 1384],
               people=[1360, 1390, 1396, 1402, 1540, 1678, 1408])),
 7: dict(sub="AT COLABS, KARACHI",
   clips=dict(wide=[], laptops=[], speaker=[], people=[], group=[]),
   photos=dict(group=[3122, 3127], wide=[3097, 3102, 2821, 2826], laptops=[2671, 2696, 2831, 2836, 2841, 2861, 2801], speaker=[2706, 2811, 3017, 3052, 3067, 2816],
               people=[2741, 2886, 3112, 3107, 2881, 3072, 2751])),
}
