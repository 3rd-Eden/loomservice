# Lay out a branch on the Beta wall

[Print library](../../index.html#branch) · [Clamp assembly](../Clamp/START.md) · [Print and clearance checks](Checks.md) · [Spring jaw and braid guides](Hold.html)

![A six-way connector on the left feeds a main run and an upper branch. Four insulated leads sit in the comb. The upper pair turns over the former.](Board.png)

This example starts with a six-way shell. Two leads go up and turn over the round former. The other four continue to the comb. The colors show the paths only. Use your own circuit list, cavity numbers and measurements from the car.

**Have a clamp already?** Print the [three routing stations in 3MF](../../Print/Loom_kit.3mf) or [STL](../../Print/Loom_kit.stl). Each head has its own wall base, long key and two plugs. For the clamp and all three stations together use the [complete 3MF](../../Print/Harness.3mf) or [STL](../../Print/Harness.stl). To try one head, use its individual STL below with an existing fork base. A [spare mount](../../Print/Mount.stl) fits all four heads.

**Need both hands to wrap a split?** Use a [spring hold-down](Hold.html) on the trunk and one on each outgoing branch. These jaws use the same bases. The [trial plate](../../Print/Hold_trial.3mf) gives you one head for an existing base and two guides for expandable braid. The separate [Y plate](../../Print/Branch_set.3mf) includes three complete mounts. See the [print and fit notes](Hold.md).

## Prepare a twisted pair

Use the [handwheel and two grips](Twist.html) before you fit the contacts. Park the supply reels first. Load two loose cut wires from the front. Keep light tension as the spindle moves. Park the wheel with the slots towards you. Tape both ends, support the pair and open one grip at a time. Check the relaxed pitch against the circuit drawing. Move the pair to the routing heads.

[See the wall layout](Pairbench.png) · [Check the available travel](Twist.html#length) · [Prototype plates](Twist.html#print)

## Prepare the board

1. Measure the route on the car with a flexible sample. Mark one connector face as the start. Mark each branch, clip, pass-through and far end on the sample. Include the slack you need to connect and service the parts. Transfer the marks to painter’s tape on the panel. Mark the latch direction and the face you use for cavity numbers. A view from the wire end can reverse the order.
2. Place the clamp at the start. Choose the angle before loading wires. Keep a radius of about 130 mm clear around the pivot to turn the open clamp. Keep the reel tails above the route. Pull out a length by hand and leave slack before you park a wire. Keep reel tension off the connector.
3. Put the saddle beyond the split. Leave a hand width on either side of the junction for tape. Put a comb near free ends and a former where the run changes direction. For a second endpoint, fit another clamp. Use open forks between stations to support a long run.
4. In the drawing the saddle is about 190 mm right of the clamp, the comb 320 mm right and 26 mm lower, and the former 430 mm right. These are example positions relative to the pivot. Use the nearest suitable panel holes. Do not drill the panel from the drawing.
5. On each base put the slot at upper right. Push both plugs in from the front with one empty panel hole between them. Slide the head in from the right and insert the long key from above. Leave about 55 mm free above the key and at least 30 mm of slide travel to the right of each head. Allow extra room for your fingers. Check that the key seats and that a light pull leaves the base flat.

[Base orientation](../Clamp/Foot.png) · [Long key](../Clamp/Key.png) · [Original forks](../Forks/README.md)

## Leave room for the reel row

![Upper row with three wire spools and two wider rolls over the branch layout](Bench.png)

The complete harness plate contains the four lower stations. The existing [32 mm wire](../../Print/32_station.stl) and [64 mm wide](../../Print/64_station.stl) reel plates supply the upper row separately.

In this example the reel axes are about 264 mm above the clamp pivot. The adjacent center spacings are approximately 103, 103, 120 and 138 mm from left to right. The illustrated tails extend 28 mm below the guides. Shorten or move any tail that enters the work area. Leave room above the reels to lift the short keys. Before you load a shell, try turning the empty clamp and changing one reel.

[Change a reel from the front](../../index.html#reel-change) · [Load and park wire or heatshrink](../Spools/START.md)

## Print and try the heads

Keep the supplied orientation. The saddle and comb lie on their sides. The former stands on its foot. Start with PETG at 100% in mm, a 0.4 mm nozzle, 0.16 mm layers, four walls, 35% gyroid infill and supports off. Print by layer. Preserve the plug settings that fit your own wall.

Check for first-layer flare, strings across the slots and rough edges. Move each comb finger slightly by hand. It must move separately and return. Test insertion and release with a short offcut. Stop if a finger sticks, turns white or scores the jacket. Use the open fork for material that resists the comb.

### 1 · Hold the connector

Face the latch toward you. Grip the solid housing walls with light fingertip pressure. Leave the mating lip, seals and wires free. Support the housing by hand when you insert contacts. For a large change of angle, free the leads first. [See the pull and turn action](../Clamp/View.html).

### 2 · Set the branch

Rest the trunk on the lower shelf of the [branch saddle](../../Parts/Branch.stl). Route the takeoff onto the upper shelf with a gradual curve. The shelves are 34 mm apart vertically. Adjust the saddle position until the branch follows the measured route with no pull on the shell. Keep temporary wraps to the side of the saddle so you can lift the finished bundle out.

![The lower shelf supports the trunk. The takeoff follows the upper shelf.](Saddle.png)

### 3 · Keep loose ends in order

Use the [six-slot comb](../../Parts/Comb.stl) for individual insulated leads. Pick a consistent top-to-bottom order and write the actual cavity numbers on tape beside the slots. Put each wire on the end of a shelf. Slide the jacket toward the wall under the rounded finger. It should settle behind the tip. Leave enough free wire beyond the comb for work. Keep terminals, labels and seals out of the slot.

Try jackets about 1.5–4.2 mm across on scrap first. Measure the outside of the insulation. Wire gauge alone does not give that dimension. The comb keeps ends apart. A lead can still slide lengthwise. Keep tension off it.

![Four wire jackets rest behind independent spring tips. The terminal ends stay clear.](Comb.png)

### 4 · Shape the return

Lay the run on the straight cylindrical face of the [round former](../../Parts/Former.stl). The contact radius is 25 mm and the face is 26 mm wide. Keep the run off the tapered neck. If the material needs a larger radius, move the supports apart and make a free curve. Check the bend requirement for your actual wire, cable or sleeve.

For a broad return use two formers spaced to match the measured path. Leave slack to slip the loop over the front rims. Mark the loop ends on tape. Compare the path with the sample again before you cut or close the sleeve.

![A sleeved pair curves over the former. The rim faces the user.](Former.png)

## Remove a completed run from the front

1. Support the loom. Leave any connector in its clamp until the branch is free.
2. Hold each jacket near its slot. Bring it toward you past the spring. Do not pull on a terminal or feed a connector through a slot.
3. Give the return some slack. Lift it over the 1 mm front rim. Remove the upper branch from the saddle first. Lift the lower bundle about 9 mm to clear the lip and bring it forward.
4. Hold the housing and open the clamp. Lift the loom off as a unit. Move it to the bench for heat and forceful work. Verify the route against the car before you finish the wrap.

![Side views of a jacket entering the comb and a bundle leaving the saddle](Use.svg)

The open supports and temporary end retention follow the workflow shown in the [Panduit Quick-Build harness board bulletin](https://www.panduit.com/content/dam/panduit/en/website/landing-pages/documents/quick-build-harness-board-system-product-bulletin-web-frcb20-sa-eng.pdf#page=7). The heads here are original prototypes for the Beta base. The drawings are fixture examples. They do not specify a vehicle harness or a pinout.
