"""Render the generated snake's real contribution cells without animation."""
from html import escape
from pathlib import Path
from sys import argv
from xml.etree import ElementTree as ET
import re

def calendar(svg):
    root = ET.fromstring(svg)
    ns = {'s':'http://www.w3.org/2000/svg'}
    css = root.find('s:style', ns).text or ''
    colors = dict(re.findall(r'--c([0-4]):(#[0-9a-fA-F]{6})(?=[;}])', css))
    classes = dict(re.findall(r'\.c\.([a-z0-9]+)\{fill:var\(--c([1-4])\);', css))
    if len(colors) != 5:
        raise ValueError('Expected all five contribution levels in the snake CSS')
    cells = []
    for rect in root.findall('s:rect', ns):
        names = rect.get('class','').split()
        if not names or names[0] != 'c':
            continue
        if len(names) not in (1,2) or (len(names)==2 and names[1] not in classes):
            raise ValueError('Unknown contribution cell class')
        x,y = int(rect.attrib['x']),int(rect.attrib['y'])
        if not 0<=x<850 or not 0<=y<110:
            raise ValueError('Unexpected contribution calendar coordinates')
        cells.append((x,y,classes[names[1]] if len(names)==2 else '0'))
    if not 350<=len(cells)<=380 or len({(x,y) for x,y,_ in cells}) != len(cells):
        raise ValueError('Unexpected or repeated contribution calendar cells')
    blocks = ''.join(f'<rect x="{24+x}" y="{49+y}" width="12" height="12" rx="2" fill="{escape(colors[level])}"/>' for x,y,level in cells)
    legend = ''.join(f'<rect x="{736+i*17}" y="175" width="12" height="12" rx="2" fill="{colors[str(i)]}"/>' for i in range(5))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 210" width="880" height="210" role="img" aria-label="GitHub contribution calendar">'
            '<rect width="880" height="210" rx="13" fill="#0d0a0c"/><text x="24" y="32" fill="#f2dedf" font-family="monospace" font-size="17">GitHub contribution calendar</text>'
            + blocks + '<text x="684" y="186" fill="#b6a4a8" font-family="monospace" font-size="12">Less</text>' + legend
            + '<text x="827" y="186" fill="#b6a4a8" font-family="monospace" font-size="12">More</text></svg>')

if __name__ == "__main__":
    src, out = map(Path, argv[1:])
    out.write_text(calendar(src.read_text(encoding='utf-8')), encoding='utf-8')
