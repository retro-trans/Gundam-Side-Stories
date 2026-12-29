"""Compare an extracted disc folder with the image it came from, byte for byte."""
import sys
from pathlib import Path
import ps3_disc
bad = 0
with open(sys.argv[1], "rb") as image:
    root, enc = ps3_disc.volume_root(image)
    for path, extents in ps3_disc.logical_files(ps3_disc.walk(image, root, enc)):
        same = True
        with (Path(sys.argv[2]) / path).open("rb") as f:
            for e in extents:
                image.seek(e.sector * 2048)
                left = e.size
                while left:
                    n = min(left, 1 << 24)
                    if image.read(n) != f.read(n):
                        same = False
                    left -= n
            same = same and not f.read(1)
        bad += not same
        print("ok " if same else "BAD", path, flush=True)
sys.exit(bool(bad))
