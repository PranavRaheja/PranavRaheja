"""Builds the light and dark SVGs in assets/ from profile.json.

Usage:  python3 scripts/build.py assets profile.json
You normally never run this by hand: the GitHub Action in
.github/workflows/build.yml runs it whenever profile.json or this file changes.

The name, tagline, location and stack come from profile.json.
The two project cards (rahegate, boundrai) are drawn in this file.
"""
import json
import os
import sys
from xml.sax.saxutils import escape as e

OUT = sys.argv[1]
CFG = json.load(open(sys.argv[2] if len(sys.argv) > 2 else "profile.json", encoding="utf-8"))
W = 840
MONO = "ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', monospace"
SERIF = "'Iowan Old Style', 'Palatino Linotype', Palatino, Georgia, 'DejaVu Serif', serif"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, 'DejaVu Sans', sans-serif"

THEMES = {
    "dark": dict(fg="#e6edf3", muted="#8b949e", faint="#30363d", accent="#ff7b72", ok="#3fb950", bg="#0d1117"),
    "light": dict(fg="#1f2328", muted="#656d76", faint="#d0d7de", accent="#cf222e", ok="#1a7f37", bg="#ffffff"),
}


def svg(h, body, t, css=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">
<style>
.m{{font-family:{MONO};}} .s{{font-family:{SERIF};}} .n{{font-family:{SANS};}}
.fg{{fill:{t['fg']};}} .mu{{fill:{t['muted']};}} .ac{{fill:{t['accent']};}} .ok{{fill:{t['ok']};}}
{css}
</style>
{body}
</svg>
"""


def header(t):
    o = [
        f'<text class="m mu" x="2" y="20" font-size="12">{e(CFG["coords"])} · {e(CFG["location"])}</text>',
        f'<text class="s fg" x="0" y="82" font-size="56" letter-spacing="-1">{e(CFG["name"])}</text>',
        f'<text class="m mu" x="2" y="114" font-size="13">{e(CFG["tagline"])}</text>',
    ]
    return svg(128, "\n".join(o), t)


def label(name, t):
    x0 = 2 + 7.8 * len(name) + 14
    body = (f'<text class="m mu" x="2" y="22" font-size="13" letter-spacing="1">{e(name)}</text>'
            f'<line x1="{x0}" y1="18" x2="{W-2}" y2="18" stroke="{t["faint"]}"/>')
    return svg(32, body, t)


def node(x, y, w, text, cls, t, h=28):
    return (f'<rect class="{cls}" x="{x}" y="{y-h/2}" width="{w}" height="{h}" rx="6" fill="none" stroke="{t["faint"]}"/>'
            f'<text class="m fg" x="{x + w/2}" y="{y+4}" font-size="12" text-anchor="middle">{e(text)}</text>')


def lit(name, start, end, T, t):
    """One node lights up from start to end (seconds) in a loop of T seconds."""
    a, b = start / T * 100, end / T * 100
    return (f"@keyframes {name}{{0%,{max(a-1,0):.1f}%{{stroke:{t['faint']}}}{a:.1f}%,{b:.1f}%{{stroke:{t['accent']}}}"
            f"{min(b+1,100):.1f}%,100%{{stroke:{t['faint']}}}}}"
            f".{name}{{animation:{name} {T}s ease-in-out infinite;}}")


def card_top(o, title, meta, lines, link, t, h):
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{h-2}" rx="10" fill="none" stroke="{t["faint"]}"/>')
    o.append(f'<text class="s fg" x="28" y="52" font-size="30">{e(title)}</text>')
    o.append(f'<text class="m mu" x="{28 + 15.5*len(title) + 14}" y="50" font-size="12">{e(meta)}</text>')
    o.append(f'<text class="m mu" x="{W-28}" y="50" font-size="12" text-anchor="end">{e(link)} ↗</text>')
    for i, ln in enumerate(lines):
        o.append(f'<text class="n fg" x="28" y="{84 + i*21}" font-size="14">{e(ln)}</text>')


def status_lines(o, css, items, y, T):
    """Status text that swaps in place: (start, end, css-class, text)."""
    for i, (a, b, cls, txt) in enumerate(items):
        p0, p1 = a / T * 100, b / T * 100
        n = f"st{i}"
        css.append(f"@keyframes {n}{{0%,{p0:.1f}%{{opacity:0}}{p0+1:.1f}%,{p1:.1f}%{{opacity:1}}{p1+1:.1f}%,100%{{opacity:0}}}}"
                   f".{n}{{opacity:0;animation:{n} {T}s linear infinite;}}")
        o.append(f'<text class="m {cls} {n}" x="28" y="{y}" font-size="12.5">{e(txt)}</text>')


def rahegate(t):
    T, H = 12.0, 256
    o, css = [], []
    card_top(o, "rahegate", "python · terraform · aws", [
        "multi-account aws security detection and cloudtrail analytics.",
        "remediation runs only after a human approves the exact change, then gets verified and logged.",
    ], "repo", t, H)
    steps = ["detect", "preflight", "approve", "remediate", "verify", "audit"]
    arrive = [0.4, 1.6, 2.8, 6.4, 7.6, 8.8]
    leave = arrive[1:] + [10.6]
    x, y = 28, 154
    centers = []
    for i, s_ in enumerate(steps):
        w = 9 * len(s_) + 28
        centers.append(x + w / 2)
        css.append(lit(f"r{i}", arrive[i], leave[i], T, t))
        o.append(node(x, y, w, s_, f"r{i}", t))
        x += w
        if i < len(steps) - 1:
            o.append(f'<line x1="{x+6}" y1="{y}" x2="{x+22}" y2="{y}" stroke="{t["faint"]}"/>')
            x += 28
    # dot travelling under the boxes
    fr = [f"0%{{transform:translateX({centers[0]:.0f}px);opacity:0}}"]
    for i, c in enumerate(centers):
        a = arrive[i] / T * 100
        hold = leave[i] / T * 100 - 4
        fr.append(f"{a:.1f}%{{transform:translateX({c:.0f}px);opacity:1}}")
        fr.append(f"{hold:.1f}%{{transform:translateX({c:.0f}px);opacity:1}}")
    fr.append(f"94%,100%{{transform:translateX({centers[-1]:.0f}px);opacity:0}}")
    css.append("@keyframes rdot{" + "".join(fr) + f"}}.rdot{{animation:rdot {T}s ease-in-out infinite;}}")
    o.append(f'<circle class="rdot" cx="0" cy="{y+24}" r="3.5" fill="{t["ok"]}"/>')
    status_lines(o, css, [
        (0.4, 2.7, "mu", "> S3_PAB_INCOMPLETE in a workload account. running preflight checks..."),
        (2.8, 6.3, "ac", "> waiting for a human to approve. nothing changes until then."),
        (6.4, 8.7, "ok", "> approved. PutBucketPublicAccessBlock on the listed bucket only."),
        (8.8, 11.2, "ok", "> verified by a separate read-only role. audit record locked in s3."),
    ], 206, T)
    o.append('<text class="m mu" x="28" y="232" font-size="12">step functions · dynamodb · s3 object lock · eventbridge · checkov</text>')
    return svg(H, "\n".join(o), t, "".join(css))


def boundrai(t):
    T, H = 13.0, 346
    o, css = [], []
    card_top(o, "boundrai", "python · langgraph · mcp", [
        "a local authorization gateway for ai agents. it checks the tool, its arguments and the",
        "task's scope before an agent acts. retrieved documents can inform it, but never grant access.",
    ], "repo", t, H)
    cy = 176
    wire = lambda d: f'<path d="{d}" fill="none" stroke="{t["faint"]}"/>'
    paths = [
        "M132 176 L168 176",
        "M272 176 C 296 176, 296 134, 320 134", "M272 176 L320 176", "M272 176 C 296 176, 296 218, 320 218",
        "M404 176 L440 176", "M590 176 C 618 176, 618 134, 650 134", "M404 134 L650 134", "M404 218 L440 218",
    ]
    for d in paths:
        o.append(wire(d))
    # the packet travels along the wires, drawn under the boxes
    route = "M80 176 L220 176 L272 176 L362 176 L404 176 L515 176 L590 176 C 618 176, 618 134, 650 134 L705 134"
    o.append(f'<circle r="3.5" fill="{t["ok"]}" opacity="0">'
             f'<animateMotion dur="{T}s" repeatCount="indefinite" path="{route}" calcMode="linear" '
             f'keyPoints="0;0;0.22;0.22;0.444;0.444;0.685;0.685;1;1" keyTimes="0;0.10;0.15;0.25;0.28;0.51;0.54;0.65;0.70;1"/>'
             f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" values="0;1;1;0;0" keyTimes="0;0.03;0.86;0.9;1"/>'
             f'</circle>')
    bg = t["bg"]
    def box(x, yy, w, text, cls):
        return (f'<rect x="{x}" y="{yy-14}" width="{w}" height="28" rx="6" fill="{bg}"/>' + node(x, yy, w, text, cls, t))
    o.append(box(28, cy, 104, "tool call", "b0"))
    o.append(box(168, cy, 104, "policy", "b1"))
    o.append(box(320, cy - 42, 84, "allow", "bx"))
    o.append(box(320, cy, 84, "review", "b2"))
    o.append(box(320, cy + 42, 84, "deny", "bx"))
    o.append(box(440, cy, 150, "approve once", "b3"))
    o.append(box(650, cy - 42, 110, "tool runs", "b4"))
    o.append(box(440, cy + 42, 90, "logged", "bx"))
    for name, a, b in [("b0", 0.2, 1.6), ("b1", 1.6, 3.3), ("b2", 3.3, 6.6), ("b3", 6.6, 8.4), ("b4", 8.4, 11.2)]:
        css.append(lit(name, a, b, T, t))
    status_lines(o, css, [
        (0.2, 3.2, "mu", "> agent wants send_email. the recipient came from a retrieved document."),
        (3.3, 6.5, "ac", "> retrieved text can't grant authority. sent to a trusted operator for review."),
        (6.6, 8.3, "ok", "> operator approves this exact call. the approval works once."),
        (8.4, 11.6, "ok", "> tool runs, decision logged."),
    ], 262, T)
    o.append('<text class="n mu" x="28" y="298" font-size="13">agentdojo workspace replay: 0/560 attack goals reached (tool allowlist: 16/560),</text>')
    o.append('<text class="n mu" x="28" y="319" font-size="13">28/40 clean tasks completed (allowlist: 38/40). stricter on purpose, and it costs some tasks.</text>')
    return svg(H, "\n".join(o), t, "".join(css))


def stack(t):
    groups = list(CFG["tools"].items()) + [("certs", CFG["certs"])]
    o, y = [], 20
    max_chars = 88  # about the width of the line at 14px
    for g, items in groups:
        o.append(f'<text class="m mu" x="2" y="{y}" font-size="13">{e(g)}</text>')
        lines, cur = [], ""
        for it in items:
            piece = it if not cur else cur + " · " + it
            if len(piece) > max_chars and cur:
                lines.append(cur)
                cur = it
            else:
                cur = piece
        lines.append(cur)
        for ln in lines:
            o.append(f'<text class="n fg" x="150" y="{y}" font-size="14" word-spacing="3">{e(ln)}</text>')
            y += 22
        y += 10
    return svg(y - 14, "\n".join(o), t)


assets = {
    "header": header,
    "label-projects": lambda t: label("projects", t),
    "rahegate": rahegate,
    "boundrai": boundrai,
    "label-stack": lambda t: label("stack", t),
    "stack": stack,
}
os.makedirs(OUT, exist_ok=True)
for name, fn in assets.items():
    for theme, t in THEMES.items():
        with open(os.path.join(OUT, f"{name}-{theme}.svg"), "w", encoding="utf-8") as f:
            f.write(fn(t))
print("ok")
