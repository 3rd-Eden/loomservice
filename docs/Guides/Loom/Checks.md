# Fixture checks · 26 December 2026

[Print library](../../index.html) · [Clamp instructions](../Clamp/START.md) · [Routing instructions](START.md) · [Spring and braid checks](Hold.md) · [Test scripts](https://github.com/3rd-Eden/loomservice/blob/main/Design/README.md)

**Prototype status.** The threaded carrier, one-piece pad, routing heads, spring jaw and two braid guides passed the digital checks below. They still need a physical print. For an existing spring clamp, start with the [two-piece upgrade](../../Print/Clamp_update.3mf). Keep the original thumbwheel and pivot hardware.

## First use

| Check | Expected result | If it fails |
| --- | --- | --- |
| Turn the thumbwheel in the bare carrier | It starts square and travels by hand. | Back it out. Check for strands or a sagging bridge in the bore. Do not force it. |
| Fit the pad and open the empty jaws a few turns | The two fingers close. The pad turns and rises with the screw. | Check the direction, the floor under the button and both lips above it. Stop if it slips off. |
| Brace the base and pull the solid carrier about 3 mm | All four pins clear. The keeper stays in its groove. | Stop if a plug lifts or the washer shifts. Inspect the base, keeper and spring gap. |
| Turn one step and release | All four pins seat. The carrier resists a light twist. | Check alignment and clear strings from the leaf. Do not pull harder. |
| Grip a spare shell and release it | Light pressure holds the body. The latch moves and the shell stays unmarked. | Reposition on parallel flats. Keep the seal and latch away from the contact surfaces. |
| Insert a wire offcut, route it and lift it out | One finger moves at a time. The jacket comes out without a mark. | Stop if the spring snags or the slot cuts the jacket. Use the open fork instead. |
| Recheck after a night with empty jaws | The washer and plugs stay seated. The leaf returns the carrier. | Stop if the leaf has taken a set, turned white or cracked. |

## Model checks

Run `./Rebuild.command --verify` from the Beta C45PRO folder to repeat the offline geometry, layer, file and update tests. The Studio import and slice checks use a separate application.

- The build checks that each part is one closed solid on the bed. It reads the STL files back, checks spacing and verifies the mesh, name and transform of each 3MF object. The eleven 3MF files also retained their names, triangle counts and positions through an import and export in Bambu Studio.
- The [layer check](https://github.com/3rd-Eden/loomservice/blob/main/Design/test_layers.py) sampled all 21 distinct parts across the harness, Y-junction and pair twister plates at 0.16 mm and 0.20 mm with a 0.20 mm first layer. Every separate section above the first layer overlapped material on the previous layer. Local overhangs and bridges remain.
- The [clamp test](https://github.com/3rd-Eden/loomservice/blob/main/Design/test_clamp.py) checks installation and positive retention. It checks all 12 seated positions, a 5° twist from each seat, spindle clearance at 1° intervals during a full turn at 3 mm pull, the keeper sweep and the spring stop. It checks the assembly sequence in the viewer, including 61 pad positions at 0.25 mm intervals. A separate sensitivity check varied the screw button diameter from 9.6 to 10.4 mm and scaled its neck in proportion. The relaxed fingers still blocked a straight exit at both extremes. The fixed shoulder blocked a vertical exit. This assumes the fingers can flex and close again.
- The thread test covers 24 phases over a full turn, entry, travel, the end limits and a deliberately incorrect phase. The [housing checks](../Clamp/START.md#reference-checks) use 18 rectangular envelopes. They do not model each supplier’s latch or boot.
- For each of the 18 boxes the clamp test checked a 60 mm straight approach to both end faces and a 12 mm diameter probe from the front at the center. It checked the grip area from both sides, a 9 mm band around the wheel and 10 mm of room above it. These are geometric probes. Check the actual shell, insertion tool and fingers. One 30° step moves the far corner of the largest example by 17.4 mm in the plane of the board. This distance does not specify the required wire slack.
- The [routing test](https://github.com/3rd-Eden/loomservice/blob/main/Design/test_loom.py) checks the head and key insertion paths. It checks lift-out of 2–18 mm reference bundles, the six separate comb slots with estimated spring movement for 1.5–4.5 mm jackets, and removal over the former rim after adding slack. Start with scrap in the narrower 1.5–4.2 mm range. Check jacket condition.
- The [spring and braid test](https://github.com/3rd-Eden/loomservice/blob/main/Design/test_hands.py) checks the base, key, upper stop, two 22 mm fingertip clearance circles and the example Y. The thumb sits over the rear ribs. The index finger lifts the outer end of the tab. The path leaves at least 1 mm below the fingertip in the sampled release positions. It samples removal of round bundles from 4 to 12 mm. Start with scrap at 4–10 mm. The leaf shape is an estimate based on a constant length and a tapered section. This model cannot establish grip or fatigue life.
- The same test checks the two socket widths, the windows and the closed ends. A smooth test ring with 0.25 mm radial clearance passes over each tip. An undersize ring stops. Real braid can catch on a seam or a strand.
- The [reel layout test](https://github.com/3rd-Eden/loomservice/blob/main/Design/test_supply.py) checks both widths, the parked tails, wedge lift, short key removal, right arm slide and release from the left axle. It checks clearance above the four lower stations. The check assumes the reel stays supported during removal.
- The illustrated six paths clear the modeled supports. The example leaves the clamp room to turn. A different panel layout, a taut branch or a nearby reel can limit the motion.

## Pair twister

[Turn the wheel and inspect the lock](Twist.html) · [Assembly](Twist.html#build) · [Prototype plates](Twist.html#print)

The [twister test](https://github.com/3rd-Eden/loomservice/blob/main/Design/test_pair.py) checks both wall interfaces, 55 mm of axial travel and the pin and button paths. The journal fits inside a cylinder that clears the bearing and the raised button. The check samples the shaft section at 1° intervals and checks both axial stops. The parking tongue engages the groove on the flat. The wider shoulders keep the tongue out of the wire channel when that channel faces up.

- The test uses equal outside diameters of 1.5, 1.7, 2.0, 2.2, 2.5, 2.8 and 3.0 mm. It checks the two entry paths and long 3 mm tails through the open slots. The finger checks use 21 mm circles at the grip tabs and 19 mm cylinders at the large holes in the wheel.
- In the motion example, a 262 mm straight section becomes a helix about 252.7 mm long after ten turns. Each jacket is 2.2 mm across. The calculated change in length is about 9.3 mm. The animation keeps short straight sections at the grips. The [travel estimate](Twist.html#length) uses the **finished** length you enter.
- On both 0.16 mm plates, the estimated gaps at the centres of the empty jaws were 0.86 to 0.88 mm across 78 interior layers per grip. The straight parts of the springs were about 1.73 to 1.74 mm thick. The two legs of the wheel pin had about 1.84 mm between them at the sample line. Each button leg had about 1.75 mm of space to the centre tongue.
- The estimated lower radius of the bearing was 14.37 to 14.38 mm at the two ends. The shaft measured 13.99 to 14.00 mm on the same axis in the extrusion plan. These values come from the paths and line widths in temporary slices. They do not measure a printed part. The sloped roof above the button closes over a 1.8 mm span. The final slices reported no cantilever warning.
- A second slice at 0.20 mm kept four walls, 35% gyroid, no brim and supports off. Studio estimated 152 g and 7 h 03 min for the six parts, or 178 g and 8 h 07 min with two mounts. Both slices kept the jaw gaps open at the sample line through 63 interior layers per grip. The bearing and shaft estimates at that line stayed within 0.01 mm of the 0.16 mm results. Start at 0.16 mm for the first fit check.
- The first physical check is the [fixed grip](../../Parts/Turn_anchor.stl) with two offcuts. It uses the same jaw profile as the spindle. Stop if a wire slips or the insulation has a mark. On the full assembly, check that the pin hooks open, the shaft turns and slides freely and the button holds in both directions. Check the actual pitch after release. These checks still require a print.

## Slicer estimates

The table gives one-color estimates. Bambu Studio 02.08.02.60 sliced temporary copies of the plate geometry with the local X2D 0.4 mm nozzle and textured PEI PETG profile. The main test used 0.16 mm layers, four walls, 35% gyroid, no brim and no support. The staged STL checksums matched the published files. Estimates include the parts on each plate. Use one file format per plate.

| Plate | Parts | PETG | Estimated time |
| --- | ---: | ---: | ---: |
| [Upgrade the spring clamp](../../Print/Clamp_update.3mf) | 2 | 28 g | 1 h 24 min |
| [Clamp for an existing base](../../Print/Clamp_only.3mf) | 6 | 44 g | 3 h 07 min |
| [Clamp and mount](../../Print/Clamp_with_base.3mf) | 10 | 57 g | 3 h 44 min |
| [Three routing stations](../../Print/Loom_kit.3mf) | 15 | 126 g | 5 h 37 min |
| [Clamp and routing kit](../../Print/Harness.3mf) | 25 | 184 g | 8 h 16 min |
| [One mount](../../Print/Mount.stl) | 4 | 13 g | 46 min |
| [Spindle and carrier](../../Print/Spring_upgrade.stl) | 4 | 34 g | 2 h 02 min |
| [Trial with an existing base](../../Print/Hold_trial.3mf) | 3 | 21 g | 1 h 26 min |
| [Two more complete jaws](../../Print/Hold_pair.3mf) | 10 | 61 g | 2 h 57 min |
| [Y-junction with three mounts](../../Print/Branch_set.3mf) | 17 | 95 g | 4 h 50 min |
| [Two braid guides](../../Print/Braid_guides.3mf) | 2 | 4 g | 51 min |
| [Fixed pair grip alone](../../Parts/Turn_anchor.stl) | 1 | 21 g | 1 h 08 min |
| [Twister for two fitted bases](../../Print/Turn_trial.3mf) | 6 | 154 g | 8 h 33 min |
| [Twister with two mounts](../../Print/Turn_set.3mf) | 14 | 180 g | 9 h 46 min |

The spring hold-down trial slice had 5, 5, 4 and 3 extrusion paths across the leaf at 24, 35, 48 and 52 mm from the panel in the mounted coordinates. These counts held through 83 interior layers at 0.16 mm and 66 interior layers at 0.20 mm. Studio estimated 20.45 g and 1 h 11 min for the trial at 0.20 mm. The estimated clear socket widths on the X axis were 4.78 and 11.18 mm. The straight parts of the windows stayed open at 1.92 and 3.60 mm. The values come from the paths and the requested line widths. They are not measurements of a print.

At 0.16 mm the sampled paths for the screw and bore gave about 0.25 mm minimum radial clearance. This estimate compares rounded extrusion profiles at the same phase of the helix. The check sampled the bore and a section of the male thread. The actual screw may differ. The comb throats and pad relief slots stayed open at the sample points in the 0.16 mm slice and a second 0.20 mm slice. These checks cannot predict sag, first-layer flare, extrusion error, grip, wall retention, material creep or spring life.

Studio returned success for the slices. Its command-line log also reported missing full machine and process preset files and flagged `T65279` and `T65535` from the X2D end script. Both commands were already in the local machine profile. The current two-color 3MF projects include the X2D machine templates and two Generic PETG profiles. They do not include sliced tool paths. The STL plates contain geometry only. Open the selected plate in Studio, select your usual printer and filament and review the slice there. No job was sent to a printer.
