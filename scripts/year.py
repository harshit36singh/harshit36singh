"""Draws assets/year.svg: this year as dots, one per day. Runs daily from .github/workflows/year.yml."""
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).parent
GLYPHS = json.loads((HERE / "glyphs.json").read_text())
BUTTER, INK, PIP = "#F4E7AE", "#171716", "#FF5A1F"
COLS, STEP, LEFT, TOP = 37, 32.6, 73, 190


def text(s, style, size, x, y, anchor="start"):
    k = size / 100
    if anchor == "end":
        x -= sum(GLYPHS[style][c][1] for c in s) * k
    out = []
    for c in s:
        d, advance = GLYPHS[style][c]
        if d:
            out.append(f'<path transform="translate({x:.1f} {y}) scale({k})" d="{d}"/>')
        x += advance * k
    return "".join(out)


def draw(today):
    total = (date(today.year + 1, 1, 1) - date(today.year, 1, 1)).days
    day = today.timetuple().tm_yday
    past, future, pip = [], [], ""
    for i in range(total):
        x, y = LEFT + i % COLS * STEP, TOP + i // COLS * STEP
        if i + 1 < day:
            past.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" style="animation-delay:{i * 4}ms"/>')
        elif i + 1 > day:
            future.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8.5"/>')
        else:
            pip = (
                f'<g transform="translate({x:.1f} {y:.1f})"><g class="pip"><circle r="19" fill="{PIP}"/>'
                f'<path d="M-9 0q3.5-6 7 0M2 0q3.5-6 7 0" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/></g></g>'
            )
    label = f"Day {day} of {today.year}, {total - day} left"
    height = round(TOP + (total - 1) // COLS * STEP + 70)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1320 {height}" width="1320" height="{height}" role="img" aria-label="{label}">'
        f"<title>{label}</title><style>.on circle{{animation:on .4s both}}@keyframes on{{from{{opacity:.35}}}}"
        ".pip{animation:hop 2.4s ease-in-out infinite}@keyframes hop{0%,60%,to{transform:none}75%{transform:translateY(-9px)}88%{transform:scale(1.08,.92)}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
        f'<rect x="1.5" y="1.5" width="1317" height="{height - 3}" rx="54" fill="{INK}" stroke="{BUTTER}" stroke-width="3"/>'
        f'<g fill="{BUTTER}">{text(f"Day {day} of {today.year}", "bold", 66, 58, 118)}{text(f"{total - day} left", "thin", 66, 1262, 118, "end")}</g>'
        f'<g class="on" fill="{BUTTER}">{"".join(past)}</g><g fill="none" stroke="#8A8468" stroke-width="2.5">{"".join(future)}</g>{pip}</svg>\n'
    )


if __name__ == "__main__":
    india = timezone(timedelta(hours=5, minutes=30))
    (HERE.parent / "assets" / "year.svg").write_text(draw(datetime.now(india).date()))
