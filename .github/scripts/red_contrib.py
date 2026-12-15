"""Recolor 3-D contribution tiles without changing positions or data."""
from pathlib import Path
import re
import sys

# The source's three blue shades per level are its top and two side faces.
ROWS = (
    ((25,60,130), (21,50,109), (18,42,91), ('#4d1920','#3f151b','#321015')),
    ((25,90,210), (21,75,176), (18,63,147), ('#852022','#68191e','#51151a')),
    ((25,120,220), (21,100,184), (18,84,154), ('#b62a2a','#922023','#761b20')),
    ((25,150,230), (21,126,193), (18,105,161), ('#d5372c','#ab2925','#861f22')),
    ((25,165,240), (21,138,201), (18,115,168), ('#e84135','#bc2c28','#962324')),
)
# A current source may legitimately have zero tiles in a level.
PALETTE = {f"rgb({r}, {g}, {b})": target
           for *faces, colors in ROWS for (r, g, b), target in zip(faces, colors)}
PATTERN = re.compile(r'(?<=fill=")rgb\(\d+, \d+, \d+\)(?=")')

def recolor(svg):
    counts = set(PATTERN.findall(svg))
    if not counts or not counts <= PALETTE.keys():
        raise ValueError("Unexpected 3-D palette; retain the previous red asset.")
    return PATTERN.sub(lambda x: PALETTE[x.group()], svg)

if __name__ == "__main__":
    source, dest = map(Path, sys.argv[1:])
    dest.write_text(recolor(source.read_text(encoding="utf-8")), encoding="utf-8")
