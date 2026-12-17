# Resize the rendered PDF page to exact A4 landscape.
import sys
from pypdf import PdfReader, PdfWriter, Transformation
f = sys.argv[1]; p = PdfReader(f).pages[0]
w, h = float(p.mediabox.width), float(p.mediabox.height); A = (841.89, 595.28); s = min(A[0] / w, A[1] / h)
p.add_transformation(Transformation().scale(s).translate((A[0] - w * s) / 2, (A[1] - h * s) / 2))
p.mediabox.lower_left = (0, 0); p.mediabox.upper_right = A; p.cropbox = p.mediabox
wr = PdfWriter(); wr.add_page(p)
wr.add_metadata({'/Title': 'AI Baithak certificate template, Session 8: Beyond Vibe Coding'}); wr.write(f)
