"""Generate the landing page from the same recipes as the printable models."""

from hashlib import sha256
from html import escape
from pathlib import Path
import ams, recesses

descriptions = {
    "32_station": ("Wire station", "32 mm ratchet reel with an 8 mm guide."),
    "64_station": ("Wide station", "64 mm ratchet reel with a 46 mm guide."),
    "Retrofit": (
        "Smooth drum only",
        "Locking cap, friction clip and release tool for the earlier smooth drum.",
    ),
    "Brake_32": (
        "32 mm reel upgrade",
        "Keep the cap and right arm. Includes the 8 mm wedge.",
    ),
    "Brake_64": (
        "64 mm reel upgrade",
        "Keep the cap and right arm. Includes the 46 mm wedge.",
    ),
    "Tape_cut": (
        "Tape press for an existing holder",
        "Add the press on the right. Test with the blunt insert first. Supply one Stanley 1992 blade.",
    ),
    "Tape_set": (
        "Tape holder and press",
        "Fit a roll 5 to 19 mm wide. Includes the blunt insert and six plugs. Supply one Stanley 1992 blade.",
    ),
    "Pull_cut": (
        "Pull-down cutter for an existing holder",
        "Flared entry and a rest for one cut strip. Use the blunt insert first.",
    ),
    "Pull_set": (
        "Tape holder and pull-down cutter",
        "For one-handed use. Includes the blunt insert and six plugs. Supply one Stanley 1992 blade.",
    ),
    "Tape_park": (
        "Rack for three cut strips",
        "Optional for either cutter. Press one end of each strip onto a front pad.",
    ),
    "Tape": ("Tape holder", "For 5–19 mm tape. Allow a clear core of 22 mm."),
    "Fork_trial": (
        "Three routing forks",
        "Open, retaining and closed heads. One shared base.",
    ),
    "Clamp_repair": (
        "Old carrier only",
        "For the smooth bore and square nut only. The 3MF adds removable support under the old pad. Clear the clip slot after printing.",
    ),
    "Clamp_with_base": (
        "New clamp",
        "One threaded clamp with a base, key and two plugs.",
    ),
    "Clamp_only": (
        "Clamp on an existing base",
        "Keep your fitted fork base and long key.",
    ),
    "Spring_upgrade": (
        "Rotation mechanism",
        "Threaded carrier, adapter, washer and keeper. Supply a screw and a captive pad.",
    ),
    "Clamp_update": (
        "Upgrade your clamp",
        "Replace the carrier and pad. Keep your spring clamp’s screw, pivot and wall mount.",
    ),
    "Mount": (
        "One more base",
        "One universal base, a long key and two plugs for any loom head.",
    ),
    "Loom_kit": (
        "Three routing stations",
        "Branch saddle, comb and former, each with a complete mount. Keep your clamp.",
    ),
    "Hold_trial": (
        "Try one head",
        "One hold-down and both braid guides. Reuse an existing fork base and long key.",
    ),
    "Hold_pair": (
        "Add two heads",
        "Two hold-downs with their own bases, keys and plugs. Add these to the trial to make a set of three.",
    ),
    "Branch_set": (
        "Complete Y-junction",
        "Three hold-downs, three mounts and both braid guides. Includes all the parts for a new setup.",
    ),
    "Braid_guides": (
        "Braid guides only",
        "The small guide uses the accent filament. For this pair alone, the one-color STL saves about 16 g on the X2D.",
    ),
    "Turn_trial": (
        "Twister for two fitted bases",
        "Print six parts. Use two of your existing bases and their long keys.",
    ),
    "Turn_set": (
        "Twister with two mounts",
        "Print all six parts, two universal bases, two long keys and four plugs.",
    ),
    "Harness": (
        "Clamp and routing kit",
        "One threaded clamp and all three routing stations. Four independent mounts.",
    ),
}

# Each plate appears once. Keep the two legacy options out of normal upgrades.
groups = {
    "turn": ["Turn_trial", "Turn_set"],
    "wrapping": ["Hold_trial", "Hold_pair", "Branch_set", "Braid_guides"],
    "start": ["Clamp_update", "Clamp_with_base", "Loom_kit", "Harness"],
    "more": ["Clamp_only", "Mount", "Fork_trial", "Spring_upgrade"],
    "reels": [
        "32_station",
        "64_station",
        "Brake_32",
        "Brake_64",
        "Tape",
        "Tape_cut",
        "Tape_set",
        "Pull_cut",
        "Pull_set",
        "Tape_park",
    ],
    "legacy": ["Clamp_repair", "Retrofit"],
}
aliases = {
    "Turn_anchor": "Fixed grip",
    "Turn_spindle": "Spindle and moving grip",
    "Turn_bearing": "Slotted bearing",
    "Turn_wheel": "Handwheel",
    "Pull_guard": "Flared guard with strip rest",
    "Tape_rack": "Three-strip rack",
    "Pull_tray": "Fixed blade tray",
    "Pull_cover": "Sloped tray cover",
    "Press_body": "Guard and tape rest",
    "Press_tray": "Blade tray with spring",
    "Press_lid": "Tray cover with spring",
    "Press_key": "Spring key",
    "Press_blank": "Blunt test insert",
    "Turn_park": "Park button",
    "Turn_pin": "Wheel pin",
    "Click_pad": "Snap-on pad",
    "Pad": "Legacy pad",
    "Pad_clip": "Legacy pad clip",
    "Nut": "Legacy square nut",
    "Nut_sleeve": "Legacy nut sleeve",
    "Carrier": "Threaded carrier",
    "Thumbwheel": "Thumbwheel screw",
    "Branch": "Branch saddle",
    "Hold_down": "Spring hold-down",
    "Braid_small": "Small braid guide",
    "Braid_large": "Large braid guide",
    "Comb": "Six-slot comb",
    "Former": "R25 former",
    "Keeper": "Spindle keeper",
    "Key": "Wall key",
    "Base": "Universal base",
}


def label(key):
    return aliases.get(key, key.replace("_", " "))


def page(info, models):
    assert (
        set(info)
        == set(descriptions)
        == {n for group in groups.values() for n in group}
    )

    def dot(index):
        name, rgb = ams.PALETTE[index - 1]
        return f'<i class="swatch" style="background:{rgb}" aria-hidden="true"></i>{index} · {name}'

    def card(k):
        title, note = descriptions[k]
        d = info[k]
        items = d["parts"]
        size = " × ".join(map(str, d["mm"]))
        groups = []
        for i in (1, 2):
            subset = [(part, v) for part, v in items.items() if ams.slot(part) == i]
            lines = [f"<li>{v} × {label(n)}</li>" for n, v in subset]
            for part in items:
                if part in recesses.DETAILS and recesses.contrast(part) == i:
                    feature = recesses.DETAILS[part][1]
                    lines.append(
                        f"<li>{feature} on {label(part).lower()} (surface only)</li>"
                    )
            if lines:
                groups.append(f"<strong>{dot(i)}</strong><ul>{''.join(lines)}</ul>")
        return f"""<article id="plate-{k}">
        <a class="preview" href="Guides/AMS/{k}.png"><img loading="lazy" src="Guides/AMS/{k}.png" width="384" height="384" alt="{title} in example colors"></a>
        <h3>{title}</h3><p>{note}</p><small>{size} mm</small>
        <details><summary>{sum(items.values())} parts by filament</summary>{"".join(groups)}</details>
        <div class="downloads"><a download href="Print/{k}.3mf">AMS 3MF ↓</a><a download href="Print/{k}.stl">STL ↓</a></div></article>"""

    s = Path(__file__).with_name("library.html").read_text()
    s = s.replace("<!--palette-->", "".join(f"<span>{dot(i)}</span>" for i in (1, 2)))
    # Derive the station count and the two download paths from the actual plates.
    kits = []
    for key in ("Harness", "Loom_kit"):
        counts = info[key]["parts"]
        kits.append(
            f'<div class="kit-result" data-result="{key}">'
            f'<img src="Guides/AMS/{key}.png" width="384" height="384" alt="{descriptions[key][0]} on the print plate">'
            f'<div><strong>{descriptions[key][0]}</strong><small>{sum(counts.values())} parts · {counts["Base"]} mounts</small></div>'
            f'<div class="downloads"><a download href="Print/{key}.3mf">3MF ↓</a>'
            f'<a download href="Print/{key}.stl">STL ↓</a></div></div>'
        )
    s = s.replace("<!--layout-kits-->", "".join(kits))
    s = s.replace("<!--part-total-->", str(len(models)))
    s = s.replace("<!--plate-total-->", str(len(info)))
    public = Path(__file__).resolve().parents[1] / "docs"
    # A browser can cache an old selector after the markup for a wire path changes.
    for name in ("library.css", "library.js"):
        version = sha256((public / name).read_bytes()).hexdigest()[:12]
        s = s.replace(f'"{name}"', f'"{name}?v={version}"')
    route = public / "brand/route.svg"
    # The same drawing appears in the README and in the wire path selector.
    s = s.replace("<!--loom-route-->", route.read_text().replace('xlink:href=', 'href='))
    for token, plate in (("trial", "Fork_trial"), ("mount", "Mount")):
        count = sum(info[plate]["parts"].values())
        s = s.replace(f"<!--{token}-count-->", str(count))
    for title, keys in groups.items():
        s = s.replace("<!--" + title + "-->", "".join(card(k) for k in keys))
    rows = []
    for part in sorted(models, key=label):
        where = (
            ", ".join(
                f'<a href="#plate-{k}">{descriptions[k][0]}</a>'
                for k, d in info.items()
                if part in d["parts"]
            )
            or "Optional spare"
        )
        rows.append(
            f'<tr><td><a href="Parts/{part}.stl" download>{escape(label(part))} ↓</a><small>{part}.stl</small><small>{dot(ams.slot(part))}</small></td><td>{where}</td></tr>'
        )
    return s.replace("<!--rows-->", "".join(rows))
