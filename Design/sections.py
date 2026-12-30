"""Section drawings from the same head profiles used for clearance checks."""

from geometry import rect
import loom


def svg():
    output = [
        """<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="700" viewBox="0 0 1360 700" role="img" aria-labelledby="label">
<title id="label">Side views. Feed the jacket behind the comb finger. Lift the branch and pull it toward you.</title>
<defs><marker id="arrow" markerWidth="5" markerHeight="5" refX="4.3" refY="2.5" orient="auto"><path d="M0 0 5 2.5 0 5Z" fill="#087568"/></marker></defs>
<rect width="1360" height="700" rx="18" fill="#f3f2ed"/>
<path d="M680 22V678" stroke="#bcc3be"/>
<g font-family="Helvetica,Arial,sans-serif" fill="#192d34" font-size="24">
<g font-weight="bold" font-size="34"><text x="35" y="52">Feed one wire at a time</text>
<text x="714" y="52">Lift the bundle over the lip</text></g>
<text x="36" y="90">Push the jacket toward the wall.</text>
<text x="714" y="90">Free the top branch first. Leave slack.</text>"""
    ]

    def fill(shape, x, y, s):
        pts = [
            "M" + " L".join(f"{x+a*s:.2f} {y-b*s:.2f}" for a, b in poly) + "Z"
            for poly in shape.simplify(0.025).to_polygons()
        ]
        output.append(
            '<path d="'
            + " ".join(pts)
            + '" fill="#ef7528" stroke="#b8510d" stroke-width="1.5" fill-rule="evenodd"/>'
        )

    def wire(x, y, r, opacity=1):
        output.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="#107a71" stroke="#064e47" stroke-width="2" opacity="{opacity}"/>'
        )

    def arrow(d):
        output.append(
            f'<path d="{d}" fill="none" stroke="#087568" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" marker-end="url(#arrow)"/>'
        )

    for i, (z, lift, text) in enumerate(
        [
            (83, 0, "1    Start on the shelf."),
            (70, 2.22, "2    Slide past the spring tip."),
            (48, 0, "3    Pull forward to release."),
        ]
    ):
        y = 248 + i * 190
        fill(loom.comb_side(lift) ^ rect(37, 0, 85, 12), -332, y, 10)
        wire(-332 + 10 * z, y - 28.5, 15)
        if i == 0:
            arrow(f"M606 {y-28.5} H526")
        if i == 2:
            arrow(f"M179 {y-28.5} H251")
        output.append(f'<text x="37" y="{y+37}" font-weight="bold">{text}</text>')
    fill(loom.branch().slice(7) ^ rect(24, -20, 90, 35), 528, 399, 8)
    wire(1024, 431, 48, 0.65)
    wire(1024, 361, 48, 0.25)
    wire(1248, 361, 48, 0.18)
    arrow("M1024 406V357H1238")
    output.append(
        """<text x="718" y="578" font-weight="bold">1    Lift about 9 mm.</text>
<text x="718" y="619" font-weight="bold">2    Bring the loop toward you.</text>
<text x="718" y="660" fill="#42565c">Keep the terminals outside the slot.</text>
</g></svg>"""
    )
    return "\n".join(output)
