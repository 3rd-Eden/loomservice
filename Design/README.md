# Maintain Loom Service

Run commands from the repository root. Start at the [print library](../docs/index.html). Use the [clamp guide](../docs/Guides/Clamp/START.md), [routing guide](../docs/Guides/Loom/START.md), [spring and braid guide](../docs/Guides/Loom/Hold.html) and [pair twister guide](../docs/Guides/Loom/Twist.html) for assembly. The [fixture checks](../docs/Guides/Loom/Checks.md) record the last slicer settings, results and limits.

## Build and check

1. Edit the model in Design. Define every new plate in [catalog.py](catalog.py). Add its text and group to [guide.py](guide.py). Every recipe gets a named 3MF project and an STL. Assign each part to a filament in [ams.py](ams.py).
2. Run `./Rebuild.command`. The first run uses Python 3.14 and the pinned packages in requirements.txt. The command builds all STL parts and plates, all two-color 3MF projects, their [plate previews](../docs/Guides/AMS/), docs/index.html, the three interactive views, the routing diagram and manifest.json.
3. Run `./Rebuild.command --check`. This builds in a temporary folder and reports any missing or changed output. It does not publish.
4. Run `./Rebuild.command --verify` to check the outputs and run all offline tests. This uses temporary folders and does not print, launch a slicer or change the library. Review the assembly notes, new renders and slicer preview after any design change.

To repeat a single check, run the applicable command below.

```sh
.venv/bin/python -B Design/test_clamp.py
.venv/bin/python -B Design/test_loom.py
.venv/bin/python -B Design/test_hands.py
.venv/bin/python -B Design/test_pair.py
.venv/bin/python -B Design/test_tape.py
.venv/bin/python -B Design/test_pull.py
.venv/bin/python -B Design/test_supply.py
.venv/bin/python -B Design/test_library.py
.venv/bin/python -B Design/test_layers.py
.venv/bin/python -B Design/test_update.py
.venv/bin/python -B Design/test_clip.py
.venv/bin/python -B Design/test_payout.py
```

| Check | Scope |
| --- | --- |
| test_clamp | Spindle parts, keeper path, release stop, 12 index positions, screw phase, pad insertion and capture, 18 reference boxes and legacy spares |
| test_loom | Key and head insertion, branch lift-out, spring slots, former clearance and the six illustrated wire paths |
| test_hands | Key insertion, spring stop, branch clearance, the illustrated release path, tapered sockets and guide windows |
| test_pair | Both mounts, axial travel, full rotation, park and release, pin capture, front loading, finger clearance and the pair path |
| test_pull | Fixed cutter insertion, stud capture, split plugs, both entry ramps, adhesive pads, strip rest, rack access, tape angles and a rigid probe at selected sections |
| test_tape | Stud capture, cover and key insertion, spring clearance, wall access, roll swing, tape entry, blade travel and stops |
| test_supply | Reel placement, material at the guide, change sequence, tail and key clearance |
| test_layers | Connected sections of the harness, Y-junction, pair twister, tape press and pull-down cutter parts in print orientation at 0.16 and 0.20 mm |
| test_library | Current plate contents, 3MF names, units, filaments, previews, manifest checksums, local links and spare part coverage |
| test_update | Replacement of nested guides, simulated interruption, manual edits and independent changes to the plug, carrier, spring jaw, small guide, handwheel, press key and pull-down guard in temporary copies |
| test_clip and test_payout | Earlier friction clip, recessed starter, cap, ratchet, guides and wedges |

For a separate application check, run `.venv/bin/python -B Design/test_studio.py` with Bambu Studio installed. Use `--studio /path/to/executable` if it is in a different location. The check imports each 3MF and exports a temporary copy. It compares all object names, colors, assignments, triangle counts, positions and selected profile settings. Add `--slice` to slice the actual projects in temporary storage. This check measures prime tower clearance from the tool paths and checks that both filaments reach the parts. It does not send a job.

## AMS projects

Open the 3MF as a project in Bambu Studio. Choose any two colors. Set the color of each project filament to match the spool you plan to use. Review the printer and the two PETG presets. Set the nozzle assignments for your feeder setup. Check the slice and match each project filament to a loaded spool. The two numbers in the library refer to project filaments. You can change AMS bays without editing the model.

- **Filament 1 · Main** covers the large bodies, backplates, drums and most guides.
- **Filament 2 · Accent** covers the brake arm, release tool, keys, plugs, pressure pad, thumbwheel, cutter covers, twister wheel and smaller braid guide.
- [recesses.py](recesses.py) assigns the opposite filament to selected faces. It paints the two recessed arrows on the press, the pull-down arrow, four grooves on the clamp and the bevels and inner walls of the two large finger openings on the handwheel. The features keep their original depth. The plate builder checks each group of faces before it moves or turns the parts.
- To keep the part colors without the details, clear the color painting on the affected object in Studio and slice again. The high arrows need a taller prime tower. In the X2D test, the press kit with the arrows used about 13 g more filament than the same two-color kit without them.
- Choose the STL to print in one color. This also avoids the prime tower for small kits. For example, the X2D slice of the two braid guides used about 3.7 g in the parts and 15.6 g extra. Check the estimate for your printer.
- Use `ACCENTS` in [ams.py](ams.py) to move a whole part to filament 2 on every plate. The RGB values in `PALETTE` set the example colors in the library and Studio. You can print with other colors without a rebuild. Rebuild once to update the projects and previews. Each part has a base filament. The two-color jobs print by layer.
- [ams_x2d.json](ams_x2d.json) contains the project defaults from Bambu Studio 02.09.02.65. The base presets are Bambu Lab X2D with 0.4 mm nozzles, 0.16 mm Standard and two Generic PETG filaments. The file includes the stock X2D machine templates. The process uses textured PEI, four walls, 35% gyroid, no brim and a 35 mm prime tower. Only the old slotted pad in Clamp_repair uses a support override. Keep the 0.5 mm first layer support expansion to clear its clip.
- The builder leaves the custom projects in `bambulabs` intact. The current reel projects are in [Print](../docs/Print/).

The builder reads each component STL back for use in all dependent plates. It reuses valid layout hints or packs again inside a 245 mm square with 3.4 mm between component bounds. It checks each component, then checks part count, placement and volume after export. The 3MF preserves the STL orientations and relative positions. The builder moves the group as needed to fit both nozzles and the prime tower. It checks every vertex, face, transform and filament assignment. The projects contain no sliced tool paths.

The builder writes the site to `docs/`. Edit the page template in [library.html](library.html). Edit the Markdown guides in [docs/Guides](../docs/Guides/). The builder generates their HTML copies so that local and GitHub Pages links open the same guides.

The builder stages and validates the output. It backs up each destination before replacing it and writes the manifest last. If a generated file has a manual edit, preserve that edit elsewhere and update its design source before removing the edited output. The archive, saved slicer projects and hand-written guides are outside this process.

## Where to make changes

| Source | Scope |
| --- | --- |
| geometry.py | CAD primitives and coordinate transforms |
| wall.py | Split plug, panel spacing, universal base, long key, guides and tape holder |
| pull_cut.py | Flared pull-down guard, two fixed cartridge halves and separate strip rack. Use the key and blunt insert from tape_press.py. |
| tape_press.py | Press guard, blade tray, cover, captive key and blunt insert |
| draw_tape_parts.py and draw_tape.py | Installed and cutaway views of the tape press |
| clamp.py | Integrated thread, thumbwheel, snap-on pad, spring carrier, adapter, washer, keeper and old spares |
| fit.py | Assembly transforms, pad travel, spindle sequence and housing dimensions |
| loom.py | Split saddle, six spring slots and 25 mm radius former |
| hold.py and hold_path.py | Spring jaw, approximate leaf shape, bundle paths and layout for a Y |
| braid.py | Socket diameters, tips and inspection windows |
| hold_view.py and hold_view.html | Side profiles, thumb and finger positions, load and release controls, top views from the packed meshes |
| pair.py and pair_path.py | Six twister parts, spring motion and the demonstration wire path |
| pair_view.py, pair_view.html and pair_view.js | Offline motion view, cross-section, plate previews and travel estimate |
| draw_pair_parts.py and draw_pair.py | Assembly meshes and seven working views for the twister |
| study.py | Original concept models, including the hand paddle. The gallery now shows the rotating prototype for B. Keep the original models out of the plate recipes. |
| routes.py and supply.py | Example wire paths, station positions, fitted reels and guides |
| forks.py | Three earlier heads and the bridge |
| spools.py and payout.py | Drums, caps, arms, starter, ratchet, guides and wedges |
| Arm_blank.stl | Original 65 mm arm before the dovetail and key cut |
| catalog.py and positions.json | Printed orientations, quantities, plate membership and placement hints |
| guide.py and library.html | Print library text and layout |
| viewer.py and viewer.html | Offline WebGL clamp view and assembly controls |
| sections.py | Section drawing of the comb and saddle |
| build.py and named_plate.py | Packing, mesh checks, publication and 3MF export |
| ams.py and plate_preview.py | Part colors, tower space, project settings and previews from the plate meshes |

Dimensions are in mm. In the fitted assembly, X points right, Y points up and Z points out of the panel. Keep the bed orientation in catalog.py separate from those coordinates. The existing thumbwheel, adapter, washer, spindle keeper and front plugs are common to earlier spring clamps. Preserve these interfaces when you change the carrier.

## Refresh the renderings

The routine build regenerates both interactive views and the section drawing. The stills use a separate Blender environment so a normal print build can run without Blender. Use a Python 3.11 environment with bpy 4.3.0, NumPy 1.26.4 and Pillow 13.0.0. The label compositor uses Helvetica or DejaVu Sans. Set the shell variable `VISUAL_PYTHON` to that environment’s Python executable.

```sh
.venv/bin/python -B Design/draw_parts.py
"$VISUAL_PYTHON" -B Design/draw.py
"$VISUAL_PYTHON" -B Design/publish_views.py
```

The first command exports the fitted solids to .venv/figures. The second makes the stills from the actual parts and the example wire paths. For a draft, add `--preview Board Working Thread Load Catch` to the second command. Inspect the full stills before you publish them with the third command. After a change, update the hand-written notes and repeat the slice and physical checks that apply. Clearance checks alone cannot measure printed spring force, wear or grip.

### Refresh the spring, braid and concept renders

Use the same Blender environment as above. The source for the [spring guide](../docs/Guides/Loom/Hold.html) is in Design. The [concept gallery](../docs/Guides/Concept/Options.html) is a separate local page. These images have no effect on a plate recipe.

```sh
.venv/bin/python -B Design/draw_parts.py
"$VISUAL_PYTHON" -B Design/draw_tools.py --preview
"$VISUAL_PYTHON" -B Design/draw_tools.py
.venv/bin/python -B Design/publish_tools.py
```

Check the previews before the full render. Inspect the final images in .venv/figures before publication. To refresh one set only, give the image names to draw_tools.py. Use `Junction Lift Seat Noses Sleeve Free` for the working guide or `Splice Twist Portal Parking Clock` for the five studies. Pass `Loom` or `Concept` to publish_tools.py. The command accepts full-size PNGs only.

To update the single sheet, open [the gallery in sheet format](../docs/Guides/Concept/Options.html#sheet) at a viewport width of 1376 pixels. Capture the main element at scale 1 after the images and fonts load. Save it as [Five.png](../docs/Guides/Concept/Five.png). The large gallery images open separately for review.

The jaw and the braid tips are independent of the four original harness stations. Change their recipes in catalog.py. Keep the 3MF and STL formats together. After a rebuild, use `--verify` to check the four new recipes and the existing print library. The test changes a single item at a time in temporary copies and checks which plates changed.


### Refresh the pair twister

Run these commands in the same CAD and Blender environments. Inspect the preview and full-size images before publication. Keep the original paddle in the concept folder.

```sh
.venv/bin/python -B Design/draw_pair_parts.py
"$VISUAL_PYTHON" -B Design/draw_pair.py --preview
"$VISUAL_PYTHON" -B Design/draw_pair.py
.venv/bin/python -B Design/publish_tools.py Pair
```

The two twister recipes come from the same six parts. The complete set adds two standard mounts. Run `./Rebuild.command` to update the parts, both plate formats, the motion guide, the library and the manifest. The rebuild generates the guide from the CAD data and the two plate layouts. Render the seven still images separately with the commands above. Refresh Five.png if the view of B changes.

### Refresh the tape press

Use [the guide](../docs/Guides/Tape/Use.html) for the assembly sequence. The two press plates use one list of parts in catalog.py. The holder and all plugs come from wall.py. Run the normal rebuild after a change. Check the illustrations against the CAD before you publish them.

```sh
.venv/bin/python -B Design/draw_tape_parts.py
"$VISUAL_PYTHON" -B Design/draw_tape.py --preview
"$VISUAL_PYTHON" -B Design/draw_tape.py
.venv/bin/python -B Design/publish_tools.py Tape
```

Update [Tape.md](../docs/Guides/Tape.md) and [the tape press template](pages/Guides/Tape/Use.html) if the fit, operating sequence or slice estimates change. The build publishes both guides. Repeat the physical checks after a change in material or geometry.

### Refresh the pull-down cutter

The [one-hand guide](../docs/Guides/Pull/Use.html) is separate from the button press guide. Pull_cut and Pull_set use the same guard, tray and cover. Both also use Press_key and Press_blank. The normal rebuild updates both families when a shared part changes. Tape_park uses the separate rack and two standard plugs. The replacement housing is Parts/Pull_guard.stl. Check the motion and the fit after each edit.

```sh
.venv/bin/python -B Design/draw_pull_parts.py
"$VISUAL_PYTHON" -B Design/draw_pull.py --preview
"$VISUAL_PYTHON" -B Design/draw_pull.py
.venv/bin/python -B Design/publish_tools.py Pull
```

Review the pictures before publication. Update the assembly steps and estimates in [the cutter template](pages/Guides/Pull/Use.html) when the design changes. The modeled strip bends at the edge. The post-cut view shows the cut strip after you place it on the rest. The model cannot predict adhesion, tear force or blade safety.

## Maintain the site

All pages use [one header](navigation.html), [shared styles](../docs/site.css) and [the same menu](../docs/navigation.js). Change [the guide styles](../docs/guide.css) for screen and print layouts. Use [the tape styles](../docs/tape.css) for the two tape cutters.

Edit the assembly notes in `docs/Guides/*.md` and its subfolders. The [guide template](guide_page.html) uses the section headings for its index. Edit the clamp, spring jaw and twister views in `viewer.html`, `hold_view.html` and `pair_view.html`. Edit the other HTML sources in [pages](pages/). Run `./Rebuild.command` to publish the templates to `docs/`. The builder updates the asset URLs when the styles or scripts change.

## Maintain the library artwork

Edit [the library template](library.html) and [its stylesheet](../docs/library.css) for the front page. The [symbol](../docs/brand/signal.svg) follows the six leads in the routing example. The two magenta lines go to the former. The four blue lines go to the comb. Use [the single-color mark](../docs/brand/split.svg) and [dark lettering](../docs/brand/wordmark-ink.svg) on light backgrounds. The colors in this diagram have no effect on the AMS assignments.

The [page generator](guide.py) inserts [the routing drawing](../docs/brand/route.svg), part counts and download links. Edit [the controls](../docs/library.js) for the fixture gallery, route selection and filters. Run `./Rebuild.command` to refresh the library and the assembly guides. Keep the two font licences with the [local fonts](../docs/fonts/). Use the Latin files from `@fontsource-variable/space-grotesk` and `@fontsource/ibm-plex-mono` 6.0.2.

To update the landing page images, use the Blender environment above. Check the preview files in `.venv/figures/site` before you replace the [published images](../docs/studio/).

```sh
.venv/bin/python -B Design/draw_parts.py
"$VISUAL_PYTHON" -B Design/draw_site.py --preview
"$VISUAL_PYTHON" -B Design/draw_site.py
```

Append one or more names to select specific views. Use `Lead`, `Split`, `Comb`, `Turn`, `Path` or `Mount`.

The normal build updates the three assembled fork views. If the fork assembly changes, run `.venv/bin/python -B Design/fork_view.py` from the repository root with FFmpeg on the path. Review [the animation](../docs/Guides/Forks/Fit.gif) before publication. The animation shows assembly positions. It does not test the printed fit.

The [header](Artwork/header.svg) and [link preview](Artwork/cover.svg) refer to the same vector artwork as the site. To export the PNGs and [combined logos](../docs/brand/index.html), make `@resvg/resvg-js` 2.6.2 available to Node and run `node Design/Artwork/export.cjs`. The captions use Menlo and Helvetica Neue on macOS. Check the preview at card size and update the social preview in the repository settings if it changes.

Read the [licence guide](../LICENSE.md) before you share a revision. Use the applicable licence for each contribution and retain third-party notices.
