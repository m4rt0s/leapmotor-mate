"""The light theme is derived from the dark one, so there is one set of rules to keep.

Every rule of theme.css that paints something is repeated under html[data-theme="light"] with its
greys turned over. All of them are repeated, changed or not, so the cascade stays as it was.
"""
import colorsys
import re

# dark lightness -> light lightness, for greys (backgrounds sit low, text sits high)
CURVE = [(0, 1.0), (.09, .965), (.125, .955), (.15, .985), (.165, 1.0), (.2, 1.0), (.23, .935), (.27, .90), (.33, .84),
         (.42, .76), (.52, .56), (.62, .44), (.68, .39), (.8, .27), (.93, .12), (1, .08)]
PAINT = re.compile(r"^(color|background(-color|-image)?|border(-(top|right|bottom|left))?(-color)?|box-shadow|fill|stroke|"
                   r"outline(-color)?|caret-color|--[\w-]+)$")
COLOUR = re.compile(r"#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3,4}\b|rgba?\([^)]*\)")
MARK = 'html[data-theme="light"]'


def _turn(match, ink):
    text = match.group(0)
    if text.startswith("#"):
        h = text[1:]
        h = "".join(c * 2 for c in h) if len(h) < 6 else h
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        alpha = int(h[6:8], 16) / 255 if len(h) == 8 else 1
    else:
        parts = re.findall(r"[\d.]+", text)
        if len(parts) < 3:
            return text
        r, g, b = (float(p) / 255 for p in parts[:3])
        alpha = float(parts[3]) if len(parts) > 3 else 1
    if (r, g, b) in ((1, 1, 1), (0, 0, 0)):          # white on a coloured button, black shadows
        return text
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    if max(r, g, b) - min(r, g, b) < .16:
        for (x0, y0), (x1, y1) in zip(CURVE, CURVE[1:]):
            if x0 <= light <= x1:
                light = y0 + (y1 - y0) * (light - x0) / (x1 - x0)
                break
        sat = min(sat, .2)
    elif ink and light > .5:                          # a pale accent cannot be read on white
        light *= .62
    r, g, b = (round(c * 255) for c in colorsys.hls_to_rgb(hue, light, sat))
    return f"rgba({r},{g},{b},{alpha:g})"


def _blocks(css):
    depth, start, head = 0, 0, ""
    for i, c in enumerate(css):
        if c == "{":
            if depth == 0:
                head, start = css[start:i].strip(), i + 1
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                yield head, css[start:i]
                start = i + 1


def _scope(selector):
    parts, depth, last = [], 0, 0
    for i, c in enumerate(selector + ","):
        depth += {"(": 1, "[": 1, ")": -1, "]": -1}.get(c, 0)
        if c == "," and depth == 0:
            parts.append(selector[last:i].strip())
            last = i + 1
    out = []
    for p in parts:
        if p == ":root":
            out.append(MARK)
        elif re.match(r"html(?![\w-])", p):
            out.append(MARK + p[4:])
        else:
            out.append(f"{MARK} {p}")
    return ",".join(out)


def derive(css):
    out = []
    for head, body in _blocks(re.sub(r"/\*.*?\*/", "", css, flags=re.S)):
        if head.startswith(("@media", "@container", "@supports")):
            inner = derive(body)
            if inner:
                out.append(f"{head}{{\n{inner}}}\n")
            continue
        if head.startswith("@"):
            continue
        kept = []
        for declaration in body.split(";"):
            prop, colon, value = declaration.partition(":")
            prop = prop.strip()
            if colon and PAINT.match(prop):
                ink = prop in ("color", "fill", "stroke")
                # a rule written for the light theme already says the colour it wants
                kept.append(f"{prop}:{value if MARK in head else COLOUR.sub(lambda m: _turn(m, ink), value)}")
        if kept:
            out.append(f"{_scope(head)}{{{';'.join(kept)}}}\n")
    return "".join(out)
