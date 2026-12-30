"""Check the published library, links and contents of each new plate."""

from collections import Counter
import ams, recesses
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs"
GUIDES = SITE / "Guides"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
        self.ids = set()
        self.views = {}
        self.current = None

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "data-plate" in values:
            self.current = values["data-plate"]
            assert self.current not in self.views
            self.views[self.current] = Counter()
        if "data-part" in values:
            self.views[self.current][values["data-part"]] += 1
        for key in ["id", "data-mode"]:
            if key in values:
                self.ids.add(values[key])
        self.urls += [values[k] for k in ("href", "src") if k in values]


def links():
    files = [
        *SITE.rglob("*.html"),
        *SITE.glob("*.css"),
        *SITE.rglob("*.md"),
        ROOT / "Design/README.md",
        ROOT / "README.md",
        ROOT / "LICENSE.md",
        ROOT / "NOTICE.md",
        ROOT / "Start.html",
    ]
    content = {}
    links = []
    for path in files:
        page = Links()
        text = path.read_text()
        if path.suffix == ".html":
            page.feed(text)
            if path.is_relative_to(SITE):
                assert {"menu", "links"} <= page.ids, path
                assert text.count('aria-label="Main"') == 1, path
                assert not re.search(r"{{(site|navigation|heading|sections|root)}}", text), path
                assets = {"site.css", "navigation.js"}
                if path.is_relative_to(GUIDES):
                    assets.add("guide.css")
                    assert 'aria-current="location"' in text, path
                if path.name == "Use.html":
                    assets.add("tape.css")
                if path == SITE / "index.html":
                    assets.update({"library.css", "library.js"})
                prefix = "../" * len(path.parent.relative_to(SITE).parts)
                for asset in assets:
                    version = hashlib.sha256((SITE / asset).read_bytes()).hexdigest()[:12]
                    assert f"{prefix}{asset}?v={version}" in page.urls, (path, asset)
            page.urls += re.findall(r'url\(([^()]+\.woff2)\)', text)
        elif path.suffix == ".css":
            page.urls = re.findall(r'url\(([^()]+)\)', text)
        else:
            page.urls = re.findall(r"\]\(([^)]+)\)", text)
            for name in re.findall(r"^#+ (.+)$", text, re.M):
                page.ids.add(re.sub(r"[^a-z0-9 -]", "", name.lower()).replace(" ", "-"))
        content[path] = page
        for url in page.urls:
            a = urlsplit(url)
            if a.scheme in {"http", "https"}:
                continue
            assert not a.scheme, url
            if path.is_relative_to(SITE) and path.suffix==".html":
                assert not a.path.endswith(".md"), (path,url)
            target = (path.parent / unquote(a.path)).resolve() if a.path else path
            assert target.is_relative_to(SITE if path.is_relative_to(SITE) else ROOT) and target.exists(), (path, target)
            links.append((target, a.fragment))
    for target, fragment in links:
        if fragment and target in content:
            assert fragment in content[target].ids, (target, fragment)
    assert "#prepare-the-board" in content[GUIDES / "Loom/START-guide.html"].urls
    shown = content[GUIDES / "Loom/Hold.html"].views
    assert set(shown) == {"Hold_trial", "Hold_pair", "Branch_set", "Braid_guides"}
    recipes = json.loads((ROOT / "manifest.json").read_text())["plates"]
    twister = content[GUIDES / "Loom/Twist.html"].views
    assert set(twister) == {"Turn_set", "Turn_trial"}
    for plate, items in (shown | twister).items():
        assert items == recipes[plate]["parts"], (plate, items)
    start = set(content[SITE / "index.html"].urls)
    for folder in ("Print", "Parts"):
        for p in (SITE / folder).iterdir():
            if p.suffix in {".stl", ".3mf"}:
                assert str(p.relative_to(SITE)) in start, p
    print(len(links), "internal guide and plate links passed")


def recipes():
    manifest = json.loads((ROOT / "manifest.json").read_text())
    for name, expected in manifest["sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
    parts = {k: Counter(o["parts"]) for k, o in manifest["plates"].items()}
    revised = Counter(["Carrier", "Click_pad"])
    rotating = Counter(["Adapter", "Washer", "Keeper", "Thumbwheel"])
    wall = Counter(["Base", "Key", "Plug", "Plug"])
    heads = Counter(["Branch", "Comb", "Former"])
    assert parts["Clamp_update"] == revised
    assert parts["Clamp_only"] == rotating + revised
    assert parts["Clamp_with_base"] == rotating + revised + wall
    assert parts["Spring_upgrade"] == rotating + revised - Counter(
        ["Thumbwheel", "Click_pad"]
    )
    twister = Counter(
        [
            "Turn_wheel",
            "Turn_pin",
            "Turn_bearing",
            "Turn_spindle",
            "Turn_anchor",
            "Turn_park",
        ]
    )
    assert parts["Turn_trial"] == twister
    assert parts["Turn_set"] == twister + wall + wall
    assert parts["Pull_cut"] == Counter(
        Pull_guard=1, Pull_tray=1, Pull_cover=1, Press_key=1, Press_blank=1, Plug=4
    )
    assert parts["Pull_set"] == parts["Pull_cut"] + parts["Tape"]
    assert parts["Tape_park"] == Counter(Tape_rack=1, Plug=2)
    assert parts["Mount"] == wall
    trial = wall + Counter(["Open", "Closed", "Retaining", "Bridge"])
    assert parts["Fork_trial"] == trial
    assert (trial + wall + wall).total() == 16
    assert parts["Tape"] == Counter(Tape_holder=1, Plug=2)
    assert parts["Tape_cut"] == Counter(
        Press_body=1, Press_tray=1, Press_lid=1, Press_key=1, Press_blank=1, Plug=4
    )
    assert parts["Tape_set"] == parts["Tape_cut"] + parts["Tape"]
    assert parts["Loom_kit"] == heads + wall + wall + wall
    home = (SITE / "index.html").read_text()
    for recipe in ("Harness", "Loom_kit"):
        counts = parts[recipe]
        result = home.split(f'data-result="{recipe}"', 1)[1].split('</div></div>', 1)[0]
        for extension in ("3mf", "stl"):
            assert f'href="Print/{recipe}.{extension}"' in result, recipe
        assert f'{counts.total()} parts · {counts["Base"]} mounts' in result
    assert "<!--loom-route-->" not in home and 'id="pair"' in home and 'id="four"' in home
    assert set(re.findall(r'data-kit="([^"]+)"', home)) == {"Harness", "Loom_kit"}
    groups = set(re.findall(r'data-group="([^"]+)"', home))
    assert groups == {"all", *re.findall(r'data-kind="([^"]+)"', home)}
    assert parts["Harness"] == parts["Clamp_with_base"] + parts["Loom_kit"]
    jaw = Counter(["Hold_down"])
    sleeves = Counter(["Braid_small", "Braid_large"])
    assert parts["Hold_trial"] == jaw + sleeves
    assert parts["Hold_pair"] == jaw + wall + jaw + wall
    assert parts["Braid_guides"] == sleeves
    assert parts["Branch_set"] == parts["Hold_trial"] + parts["Hold_pair"] + wall
    assert not any(n.startswith("study_") for recipe in parts.values() for n in recipe)
    for k, ids in parts.items():
        if k != "Clamp_repair":
            assert not ({"Nut", "Nut_sleeve", "Pad", "Pad_clip"} & set(ids)), k
    projects = sorted((SITE / "Print").glob("*.3mf"))
    assert {p.stem for p in projects} == set(parts)
    assert ams.ACCENTS <= set().union(*parts.values())
    assert len({c for _, c in ams.PALETTE}) == 2
    for p in projects:
        with ZipFile(p) as z:
            assert set(z.namelist()) == {
                "[Content_Types].xml",
                "_rels/.rels",
                "3D/3dmodel.model",
                "Metadata/plate_1.png",
                ams.MODEL_SETTINGS,
                ams.PROJECT_SETTINGS,
            }
            model = ET.fromstring(z.read("3D/3dmodel.model"))
            assert model.get("unit") == "millimeter"
            names = [obj.get("name") for obj in model.find("{*}resources")]
            assert len(set(names)) == len(names)
            # Keep size suffixes such as Arm_65 and Guide_8.
            ids = [n if n in parts[p.stem] else re.sub(r"_\d+$", "", n) for n in names]
            assert Counter(ids) == parts[p.stem]
            config = ET.fromstring(z.read(ams.MODEL_SETTINGS))
            objects = config.findall("object")
            assert [o.get("id") for o in objects] == [
                o.get("id") for o in model.find("{*}resources")
            ]
            assert [
                o.find('metadata[@key="name"]').get("value") for o in objects
            ] == names
            slots = [
                int(o.find('metadata[@key="extruder"]').get("value")) for o in objects
            ]
            assert slots == [ams.slot(n) for n in ids]
            assert set(slots) == {1, 2}, p.stem
            for obj, part in zip(model.find("{*}resources"), ids):
                painted = [
                    t.get("paint_color") for t in obj[0][1] if "paint_color" in t.attrib
                ]
                if part in recesses.DETAILS:
                    assert 0 < len(painted) < len(obj[0][1]), (p.stem, part)
                    assert set(painted) == {recesses.CODES[recesses.contrast(part)]}
                else:
                    assert not painted, (p.stem, part)
            assert len(config.findall("plate/model_instance")) == len(ids)
            profile = json.loads(z.read(ams.PROJECT_SETTINGS))
            assert profile["filament_colour"] == [color for _, color in ams.PALETTE]
            assert profile["filament_type"] == ["PETG", "PETG"]
            assert "/Users/" not in str(profile) and "/tmp/" not in str(profile)
            assert profile["enable_prime_tower"] == "1"
            preview = SITE / "Guides/AMS" / (p.stem + ".png")
            assert preview.read_bytes() == z.read("Metadata/plate_1.png")
            assert preview.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    print("Print checksums, mounting counts and active components passed")


if __name__ == "__main__":
    links()
    recipes()
