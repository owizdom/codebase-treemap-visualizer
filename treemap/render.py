"""Render a treemap Node tree to a PNG image."""

import sys
import colorsys

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("Pillow is required: pip3 install Pillow", file=sys.stderr)
    sys.exit(1)

from .layout import layout

GOLDEN_ANGLE = 137.508

_font_cache = {}


def _hsl(h, s, l):
    r, g, b = colorsys.hls_to_rgb(h / 360, l / 100, s / 100)
    return (int(r * 255), int(g * 255), int(b * 255))


def _hue(node):
    return (node.color_index * GOLDEN_ANGLE + 60) % 360


def _group_fill(node):
    return _hsl(_hue(node), 35, max(68, 80 - (node.depth - 1) * 5))


def _leaf_fill(node):
    return _hsl(_hue(node), 28, 86)


def _border(node):
    return _hsl(_hue(node), 25, max(55, 68 - (node.depth - 1) * 4))


def _header_fill(node):
    return _hsl(_hue(node), 40, 25)


def _font(size, bold=False):
    key = (size, bold)
    if key in _font_cache:
        return _font_cache[key]
    candidates = (
        [
            '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
            'C:\\Windows\\Fonts\\arialbd.ttf',
        ]
        if bold
        else [
            '/System/Library/Fonts/Supplemental/Arial.ttf',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
            'C:\\Windows\\Fonts\\arial.ttf',
        ]
    )
    for p in candidates:
        try:
            f = ImageFont.truetype(p, size)
            _font_cache[key] = f
            return f
        except (IOError, OSError):
            continue
    try:
        f = ImageFont.load_default(size)
    except TypeError:
        f = ImageFont.load_default()
    _font_cache[key] = f
    return f


def _strip_ext(name):
    dot = name.rfind('.')
    return name[:dot] if dot > 0 else name


def _fmt_pct(p):
    if p >= 1:
        return f'{round(p)}%'
    if p >= 0.001:
        return f'{p:.3f}%'
    return '<0.001%'


def render(root, width, height, output):
    img = Image.new('RGB', (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    # Title
    title_h = 26
    tf = _font(16, bold=True)
    title = f'{root.name} ({root.value:,} lines, 100.0%)'
    draw.text((8, 5), title, fill=(51, 51, 51), font=tf)

    # Layout
    layout(root, 4, title_h + 2, width - 4, height - 4)

    # Draw
    _draw_node(draw, root, root.value)

    img.save(output, 'PNG')
    print(f'Saved to {output}', file=sys.stderr)


def _draw_node(draw, node, total):
    if node.depth == 0:
        if node.children:
            for c in node.children:
                _draw_node(draw, c, total)
        return

    w = node.x1 - node.x0
    h = node.y1 - node.y0
    if w < 1 or h < 1:
        return

    box = (node.x0, node.y0, node.x1, node.y1)

    if node.children:
        draw.rectangle(box, fill=_group_fill(node), outline=_border(node), width=1)
        if w > 28 and h > 16:
            fs = max(9, min(13, int(w / 16)))
            f = _font(fs, bold=True)
            draw.text(
                (node.x0 + 4, node.y0 + 2),
                node.name,
                fill=_header_fill(node),
                font=f,
            )
        for c in node.children:
            _draw_node(draw, c, total)
    else:
        draw.rectangle(box, fill=_leaf_fill(node), outline=(190, 190, 190))
        if w < 26 or h < 18:
            return
        pad = 3
        aw, ah = w - pad * 2, h - pad * 2
        if aw < 16 or ah < 14:
            return
        fs = max(7, min(14, int(min(aw / 5.5, ah / 3.2))))
        f = _font(fs)
        lh = fs + 3
        name = _strip_ext(node.name)
        lines = f'{node.value:,}'
        pct = _fmt_pct(node.value / total * 100) if total > 0 else '0%'
        x, y = node.x0 + pad, node.y0 + pad
        fill = (51, 51, 51)
        draw.text((x, y), name, fill=fill, font=f)
        y += lh
        if y + fs < node.y1 - pad:
            draw.text((x, y), lines, fill=fill, font=f)
            y += lh
        if y + fs < node.y1 - pad:
            draw.text((x, y), pct, fill=fill, font=f)
