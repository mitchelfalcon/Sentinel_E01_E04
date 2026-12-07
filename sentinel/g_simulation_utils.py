"""Shared utilities for exploratory, software-only G04-G06 models."""
from __future__ import annotations
import csv
import hashlib
import html
import json
import math
from pathlib import Path

PROVENANCE = 'SIMULACION_EXPLORATORIA_NO_RF_NO_HARDWARE'
COLORS = ['#7f294d', '#253d60', '#477d79', '#9b7849']


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value, name, low, high):
    require(type(value) in (int, float) and math.isfinite(value) and low <= value <= high, f'{name}: expected [{low}, {high}]')
    return value


def integer(value, name, low, high):
    require(type(value) is int, f'{name}: expected integer')
    return number(value, name, low, high)


def values(items, name, low, high, integral=False):
    require(isinstance(items, list) and 0 < len(items) <= 50, f'{name}: expected nonempty list of at most 50 items')
    check = integer if integral else number
    for item in items:
        check(item, name, low, high)
    require(len(set(items)) == len(items), f'{name}: duplicate values')
    return items


def ratio(n, d):
    return n / d if d else None


def pct(n, d):
    return round(100 * n / d, 6) if d else None


def quantile(items, q):
    if not items:
        return None
    v = sorted(items)
    i = (len(v)-1)*q
    lo, hi = math.floor(i), math.ceil(i)
    return v[lo] + (v[hi]-v[lo])*(i-lo)


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def write_csv(path, rows):
    require(bool(rows), f'Cannot write empty table: {path}')
    with Path(path).open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def svg_lines(path, title, x_label, y_label, series, ymax=100, ymin=0):
    """Dependency-free, numeric x-axis line plot. Missing y values are omitted."""
    w, h = 1000, 570
    l, r, t, b = 88, 970, 100, 462
    all_x = [x for _, points in series for x, y in points]
    xmin, xmax = min(all_x), max(all_x)
    if xmin == xmax:
        xmin -= 0.5
        xmax += 0.5
    if ymax <= ymin:
        ymax = ymin + 1
    def sx(x): return l+(x-xmin)/(xmax-xmin)*(r-l)
    def sy(y): return b-(y-ymin)/(ymax-ymin)*(b-t)
    def esc(s): return html.escape(str(s))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           '<rect width="100%" height="100%" fill="#fcfafb"/>',
           '<g font-family="Arial, sans-serif" fill="#253d60">',
           f'<text x="38" y="42" font-size="24" font-weight="bold">{esc(title)}</text>',
           '<text x="38" y="68" font-size="13" fill="#7f294d">SENTINEL | SIMULACION EXPLORATORIA | NO RF / NO HARDWARE</text>']
    for j in range(6):
        y = ymin+(ymax-ymin)*j/5
        py = sy(y)
        out += [f'<path d="M{l} {py} H{r}" stroke="#dcd5dc"/>', f'<text x="{l-12}" y="{py+5}" font-size="13" text-anchor="end">{y:.3g}</text>']
    for x in sorted(set(all_x)):
        px = sx(x)
        out += [f'<path d="M{px} {t} V{b}" stroke="#ece6ea"/>', f'<text x="{px}" y="{b+24}" font-size="13" text-anchor="middle">{x:g}</text>']
    out += [f'<path d="M{l} {t} V{b} H{r}" stroke="#253d60" fill="none"/>',
            f'<text x="{(l+r)/2}" y="{b+49}" font-size="15" text-anchor="middle">{esc(x_label)}</text>',
            f'<text transform="translate(24 {(t+b)/2}) rotate(-90)" font-size="15" text-anchor="middle">{esc(y_label)}</text>']
    for i, (name, points) in enumerate(series):
        c = COLORS[i % len(COLORS)]
        pts = [(sx(x), sy(y)) for x, y in sorted(points) if y is not None]
        out += [f'<polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in pts)}" fill="none" stroke="{c}" stroke-width="3"/>']
        out += [f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4.5" fill="{c}" stroke="white"/>' for x,y in pts]
        lx = l+(i%4)*220
        out += [f'<path d="M{lx} 541 h24" stroke="{c}" stroke-width="3"/>', f'<text x="{lx+30}" y="545" font-size="13">{esc(name)}</text>']
    out.append('</g></svg>')
    Path(path).write_text('\n'.join(out), encoding='utf-8')
