"""Normalize bar outlines in the existing vector asset without changing times."""
from pathlib import Path
import re
import pymupdf

root = Path(__file__).resolve().parents[1]
source = root / "figures/q2_R4_battery_gantt.pdf"
target = root / "figures/q2_R4_battery_gantt_aligned.pdf"
doc = pymupdf.open(source)
count = 0
for xref in doc[0].get_contents():
    stream = doc.xref_stream(xref).decode("latin1")
    # White task outlines shrink their visible fill; charge outlines expand it.
    # Use the same gray outline and width for both, retaining all coordinates.
    stream, n = re.subn(r"0\.65 w 1 G", "0.35 w 0.4078431373 0.4549019608 0.5098039216 RG", stream)
    count += n
    doc.update_stream(xref, stream.encode("latin1"))
assert count == 22, f"Expected 22 mission bars, found {count}"
doc.save(target, deflate=True)
doc[0].get_pixmap(matrix=pymupdf.Matrix(2, 2)).save(target.with_suffix(".png"))
print(target)
