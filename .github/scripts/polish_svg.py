"""Colour touches applied to the SVG rendered by lowlighter/metrics.

Usage: python3 polish_svg.py SOURCE DESTINATION

Safe to run again on its own output: what is already styled is left alone.
If the result is not well-formed XML the script fails and writes nothing.
"""
import re
import sys
import xml.etree.ElementTree as ET


def polish(svg):
    svg = re.sub(r'\(including ([0-9]+ forks?)\)', r'- \1', svg)

    icon_colors = [
        (r'Joined GitHub', '#79c0ff'),
        (r'(Followed|Following)', '#79c0ff'),
        (r'Contributed to', '#3fb950'),
        (r'Commits', '#3fb950'),
        (r'Pull requests reviewed', '#58a6ff'),
        (r'Pull requests opened', '#a371f7'),
        (r'Issues opened', '#3fb950'),
        (r'issue comments', '#d29922'),
        (r'organizations', '#79c0ff'),
        (r'(Sponsoring|Sponsors)', '#db61a2'),
        (r'(Starred|Stargazers)', '#e3b341'),
        (r'(Watching|Watcher)', '#58a6ff'),
        (r'license', '#d29922'),
        (r'Releases', '#ffa657'),
        (r'Packages', '#79c0ff'),
        (r'MB used', '#39c5cf'),
        (r'Forker', '#a371f7'),
    ]

    def style_field(match):
        block = match.group(0)
        if '<svg style="fill:' in block or '</svg><span>' in block:
            return block  # already polished
        for label, color in icon_colors:
            if re.search(label, block):
                block = block.replace('<svg ', f'<svg style="fill:{color};" ', 1)
                break

        if '</svg>' in block:
            head, tail = block.split('</svg>', 1)
            is_zero = bool(re.search(r'(?<!\d)0(?!\d|\.)|No license preference', tail))
            if is_zero:
                head = head.replace('<div class="field', '<div style="opacity:0.45;" class="field', 1)
            else:
                content = tail[:-6]
                # Skip tags and entities: a number inside &#39; or an
                # attribute must stay as it is.
                content = re.sub(
                    r'<[^>]*>|&[^;\s]*;|\b(\d+(?:\.\d+)?)\b',
                    lambda m: f'<span style="color:#f0f6fc;font-weight:600;">{m.group(1)}</span>' if m.group(1) else m.group(0),
                    content,
                )
                tail = f'<span>{content}</span></div>'
            block = head + '</svg>' + tail
        return block

    svg = re.sub(r'<div class="field\s*">.*?</div>', style_field, svg, flags=re.DOTALL)

    pattern = re.compile(r'<rect mask="url\(#languages-bar\)"[^>]*>')
    rects = []
    for m in pattern.finditer(svg):
        tag = m.group(0)
        w_m = re.search(r'width="([0-9.]+)"', tag)
        w = float(w_m.group(1)) if w_m else 0.0
        rects.append([m.start(), m.end(), tag, w])

    active = [r for r in rects if r[3] > 0]
    if active and not any(' stroke=' in r[2] for r in active):
        min_w = 12.0
        small = [r for r in active if r[3] < min_w]
        large = [r for r in active if r[3] >= min_w]
        deficit = sum(min_w - r[3] for r in small)
        large_total = sum(r[3] for r in large)
        if large_total > deficit:
            for r in small:
                r[3] = min_w
            for r in large:
                r[3] -= deficit * (r[3] / large_total)

        cur_x = 0.0
        out = []
        last = 0
        for start, end, tag, w in rects:
            out.append(svg[last:start])
            if w > 0:
                tag = re.sub(r'x="[0-9.]+"', f'x="{cur_x:.2f}"', tag)
                tag = re.sub(r'width="[0-9.]+"', f'width="{w:.2f}"', tag)
                tag = tag.replace(
                    '<rect mask="url(#languages-bar)"',
                    '<rect mask="url(#languages-bar)" stroke="#0d1117" stroke-width="2"',
                    1,
                )
                cur_x += w
            out.append(tag)
            last = end
        out.append(svg[last:])
        svg = "".join(out)
    return svg


def main(source, destination):
    with open(source, encoding="utf-8") as f:
        svg = polish(f.read())
    ET.fromstring(svg.encode("utf-8"))
    with open(destination, "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: polish_svg.py SOURCE DESTINATION")
    main(*sys.argv[1:])
