"""Footage for the three "building with AI" reels, all from the Session 8 Drive folder.
Clips are (name, file number in the folder listing, start second). Photos are file numbers."""
CLIPS = [
    # the room
    ("crowd1", 12, 4.0), ("crowd2", 11, 2.0), ("crowd3", 7, 5.0), ("crowd4", 24, 1.0), ("crowd5", 10, 2.0), ("crowd6", 36, 1.5), ("crowd7", 28, 9.5),
    # the speaker working with people on the floor
    ("help1", 45, 3.0), ("help2", 45, 11.0), ("help3", 28, 0.5), ("help4", 20, 1.0), ("help5", 46, 3.0),
    # the speaker
    ("talk1", 26, 0.5), ("talk2", 43, 4.0), ("talk3", 42, 14.0), ("talk4", 16, 35.0), ("talk5", 25, 10.0),
    # a build on a laptop
    ("laptop1", 55, 1.0),
    # people showing what they built
    ("demo1", 74, 2.0), ("demo2", 70, 20.0), ("demo3", 85, 45.0), ("demo4", 86, 8.0), ("demo5", 87, 30.0), ("demo6", 89, 56.0), ("demo7", 90, 40.0), ("demo8", 84, 20.0),
    # networking and the group
    ("net1", 80, 1.0), ("net2", 80, 9.0), ("net3", 79, 5.0), ("group1", 92, 30.0), ("group2", 92, 48.0), ("host1", 75, 1.0),
]
PHOTOS = dict(
    laptops=[54, 50, 30, 56, 39, 29, 49, 53, 41, 64, 31],
    women=[58, 61, 63, 37, 62, 65],
    wide=[13, 33, 34, 5],
    speaker=[18, 22, 21],
    demo=[68, 77, 72, 69, 76],
)
# The organiser's own photos from the same event (a second Drive folder). Candid ones only: on the mic, explaining
# to someone, helping at a laptop. Posed portraits and group photos are left out. Shown in the reels as "m<number>".
MINE = [10, 51, 54, 55, 57]      # 10 and 51: explaining one to one; 54, 55, 57: helping at a laptop (used inside collages only)
# Posed group photos from the organiser's folder, for the "AI Baithak is for everyone" reels (shown as "g<number>").
GROUPS = [59, 62]
