"""Cut each team portrait out of its background and locate the face.

Reads media/orig/<name>.jpg (the portraits published on ai-baithak.com/team), writes media/cut/<name>.png
(2x, transparent) and media/info.js. Only masking, resizing and sharpening: faces are never redrawn.

  python3 prep.py <path to yunet.onnx>
"""
import glob, json, os, sys
import cv2, numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove

here = os.path.dirname(os.path.abspath(__file__))
ses = new_session('isnet-general-use')
det = cv2.FaceDetectorYN_create(sys.argv[1], '', (320, 320), 0.5)
UP = 2
info = {}
for f in sorted(glob.glob(here + '/media/orig/*.jpg')):
    name = os.path.basename(f)[:-4]
    im = Image.open(f).convert('RGB')
    a = np.array(remove(im, session=ses, only_mask=True))
    m = (a > 128).astype(np.uint8)
    # keep the person only: largest blob, holes filled, edge pulled in a little to drop the old background's fringe
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    m = (lab == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    inv = 1 - m
    n, lab, stats, _ = cv2.connectedComponentsWithStats(inv)
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if x > 0 and y > 0 and x + w < m.shape[1] and y + h < m.shape[0]:
            m[lab == i] = 1
    soft = np.where(m == 1, a, 0).astype(np.uint8)
    soft = cv2.erode(soft, np.ones((3, 3), np.uint8), iterations=2)
    soft = cv2.GaussianBlur(soft, (0, 0), 1.2)
    rgba = np.dstack([np.array(im), soft])
    big = Image.fromarray(rgba).resize((im.width * UP, im.height * UP), Image.LANCZOS)
    r, g, b, al = big.split()
    rgb = Image.merge('RGB', (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2.0, percent=32, threshold=3))
    Image.merge('RGBA', (*rgb.split(), al)).save(f'{here}/media/cut/{name}.png')
    bgr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    k = 480 / bgr.shape[1]
    sm = cv2.resize(bgr, (480, int(bgr.shape[0] * k)))
    det.setInputSize((sm.shape[1], sm.shape[0]))
    _, faces = det.detect(sm)
    x, y, w, h = [float(v / k) for v in max(faces, key=lambda q: q[2] * q[3])[:4]]
    info[name] = {'w': im.width, 'h': im.height, 'face': [round(x), round(y), round(w), round(h)]}
    print(name, info[name])
open(here + '/media/info.js', 'w').write('window.TEAM_INFO = ' + json.dumps(info, indent=1) + ';\n')
