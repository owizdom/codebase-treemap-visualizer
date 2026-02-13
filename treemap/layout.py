"""Squarified treemap layout algorithm."""

PAD_TOP = 18
PAD_SIDE = 3
PAD_CELL = 1


def layout(node, x0, y0, x1, y1):
    node.x0, node.y0, node.x1, node.y1 = x0, y0, x1, y1
    if not node.children:
        return
    pt = 0 if node.depth == 0 else PAD_TOP
    cx0, cy0 = x0 + PAD_SIDE, y0 + pt
    cx1, cy1 = x1 - PAD_SIDE, y1 - PAD_SIDE
    if cx1 <= cx0 or cy1 <= cy0:
        for c in node.children:
            c.x0 = c.x1 = cx0
            c.y0 = c.y1 = cy0
        return
    children = sorted(node.children, key=lambda c: -c.value)
    _squarify(children, cx0, cy0, cx1, cy1)
    for c in node.children:
        c.x0 += PAD_CELL
        c.y0 += PAD_CELL
        c.x1 -= PAD_CELL
        c.y1 -= PAD_CELL
        c.x1 = max(c.x1, c.x0)
        c.y1 = max(c.y1, c.y0)
    for c in node.children:
        if c.children:
            layout(c, c.x0, c.y0, c.x1, c.y1)


def _squarify(items, x0, y0, x1, y1):
    if not items:
        return
    total = sum(it.value for it in items)
    if total <= 0:
        return
    remaining = list(items)
    rx0, ry0 = x0, y0
    rem_val = total
    while remaining:
        w, h = x1 - rx0, y1 - ry0
        if w <= 0 or h <= 0 or rem_val <= 0:
            break
        rem_area = w * h
        short = min(w, h)
        strip = [remaining[0]]
        s_val = remaining[0].value
        best = _worst(strip, s_val, short, rem_val, rem_area)
        idx = 1
        while idx < len(remaining):
            strip.append(remaining[idx])
            nv = s_val + remaining[idx].value
            nw = _worst(strip, nv, short, rem_val, rem_area)
            if nw <= best:
                s_val = nv
                best = nw
                idx += 1
            else:
                strip.pop()
                break
        s_area = s_val / rem_val * rem_area
        if w >= h:
            sw = s_area / h if h > 0 else 0
            sy = ry0
            for it in strip:
                ih = it.value / s_val * h if s_val > 0 else 0
                it.x0, it.y0 = rx0, sy
                it.x1, it.y1 = rx0 + sw, sy + ih
                sy += ih
            rx0 += sw
        else:
            sh = s_area / w if w > 0 else 0
            sx = rx0
            for it in strip:
                iw = it.value / s_val * w if s_val > 0 else 0
                it.x0, it.y0 = sx, ry0
                it.x1, it.y1 = sx + iw, ry0 + sh
                sx += iw
            ry0 += sh
        remaining = remaining[len(strip):]
        rem_val -= s_val


def _worst(strip, s_val, short, tot_val, tot_area):
    if s_val <= 0 or tot_val <= 0 or tot_area <= 0 or short <= 0:
        return float('inf')
    area = s_val / tot_val * tot_area
    length = area / short
    if length <= 0:
        return float('inf')
    w = 0
    for it in strip:
        ia = it.value / tot_val * tot_area
        side = ia / length
        if side <= 0:
            continue
        r = max(length / side, side / length)
        if r > w:
            w = r
    return w
