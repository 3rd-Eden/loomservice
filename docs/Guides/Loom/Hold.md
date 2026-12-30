# Spring hold-down and braid guides

[Move the jaw and wire](Hold.html) · [Print library](../../index.html#wrapping) · [Checks and slice estimates](Checks.md) · [Five concept renders](../Concept/Options.html)

Use the jaw to hold a small branch while you put tape around the split. Use the two loose guides to put expandable braid over wire ends before you fit the terminals. These parts are prototypes. Test them with an offcut first.

![One spring jaw holds the trunk. Two more hold the outgoing branches. The middle of the split is clear.](Junction.png)

## Choose one plate

| What you have | Plate | Contents |
| --- | --- | --- |
| A free fork base with its long key | [Trial 3MF](../../Print/Hold_trial.3mf) or [STL](../../Print/Hold_trial.stl) | One jaw and both guides |
| The trial fitted on the wall | [Add two 3MF](../../Print/Hold_pair.3mf) or [STL](../../Print/Hold_pair.stl) | Two jaws, two bases, two keys and four plugs |
| No free bases | [Complete Y 3MF](../../Print/Branch_set.3mf) or [STL](../../Print/Branch_set.stl) | Three jaws, three bases, three keys, six plugs and both guides |
| Only loose wire ends to cover | [Guides 3MF](../../Print/Braid_guides.3mf) or [STL](../../Print/Braid_guides.stl) | Small and large braid guides |

For a single jaw on a new mount, use the trial and [one mount](../../Print/Mount.stl). If your bases are already on the wall, you can print extra copies of the [jaw alone](../../Parts/Hold_down.stl). Open the 3MF as a project for two colors. Choose your own colors. The large braid guide uses the main filament. The small guide uses the accent filament. Use the STL for one color. Check printer and filament settings before slicing.

## Print and inspect

1. Keep the saved orientations. The complete spring jaw lies flat on one side. Each nose stands on the open end. The small window reaches the bed.
2. Start with PETG at 100% in mm. Use a 0.4 mm nozzle, 0.16 mm layers, four walls and 35% gyroid. Print by layer with supports off. Keep the plug settings that fit your own wall.
3. The small guide has a narrow footprint. If it lifts, use a small outside brim on the guides only. Check the spacing in the slicer. Keep the brim out of the sockets.
4. Remove all brim material, strings and sharp edges. Check the slot above and below the spring. The leaf must be free except at its root. Flex it only with the front tab.
5. Check the nose and the window with an offcut of the actual sleeve. A ridge at the seam can catch the braid. Stop if a strand catches.

## Fit the jaw from the front

Slide the old head to the right after you lift its long key. Leave the base and split plugs in place. On a new base, put the elongated hole at upper right. Use two split plugs from the front. Leave one empty panel hole between them.

Slide the new head in from the right. Put the narrow end of the long key in from above. Seat the key fully. Check that the head cannot slide out to the right. Leave room above the base for the key and beside the head for the next change.

### Load the wire

1. Start with a short, sleeved scrap about 7 mm across. The initial target is a 4–10 mm outside diameter. Use the [comb](START.md#3--keep-loose-ends-in-order) for a single thin wire.
2. Put your thumb on the ribs nearest the wall. With one finger, lift the outer end of the tab. Lift until you have room to move the wire below your fingertip. Leave the thin leaf alone.
3. With the other hand, move the bundle over the front lip. Lower it into the seat. Release the tab slowly. Check that the round pad rests on the sleeve.
4. Leave slack on each side. The jaw holds a branch in place for light work. It does not take the pull from a reel or lock a wire along its length.

![Round spring pad on the sleeve with the front lip below it.](Seat.png)

### Tape and remove the branch

Put one jaw on each side of the split and a third on the takeoff. Keep the tape points in the gap between the heads. Move the bases to match the measured route on the car. Use short strips of tape where a full roll cannot turn freely.

Support the junction. Lift the tab. Raise the wire about 4 mm over the lip and bring it towards you. Let go of the tab only when the wire is past your finger. Free the top run first, then the lower run and the trunk. Remove the loom for a full wrap or heat. Never pull a connector through a spring jaw.

![With the upper tab lifted, the bundle comes out through the front.](Lift.png)

## Choose the braid guide

| Part | Socket inside Ø | Straight depth | Outside Ø | First sleeve to try |
| --- | ---: | ---: | ---: | --- |
| [Small](../../Parts/Braid_small.stl) | 4.8 mm | 12.6 mm | 7.2 mm | SPDFKS39, 3–9 mm |
| [Large](../../Parts/Braid_large.stl) | 11.2 mm | 20.0 mm | 14.4 mm | SPDFKS719, 7–19 mm |

The last column shows example sleeve sizes. The sleeve range does not give the inside diameter of an actual cut end. The socket sizes are CAD dimensions. Check both fits. The wire ends must fit inside the socket with room to spare. The bunched sleeve must pass over the outside of the guide. Choose the smaller guide whenever both checks pass.

1. Align the loose ends. Push them into the flat end of the guide. Look through the window. Keep all the wires inside the socket. Use the guide before you fit contacts or seals.

![A group of wire ends in the large guide. The small guide lies beside it.](Noses.png)

2. Hold the wires against the inside of the nose. Bunch the braid to open the end. Move the braid over the tip in short steps. Keep the guide in contact with the wires. If a strand catches, work the braid back off and check the seam.

![The braid slides over the rounded end of the cap.](Sleeve.png)

3. When the complete guide comes through the far end, hold the wires. Slide the cap forwards off the ends. Account for the cap before you close the loom.

![The cap is off the wire ends. The sleeve is on the bundle.](Free.png)

## Before you print more

| Trial | Pass condition | Stop if |
| --- | --- | --- |
| Move the empty tab ten times | It returns to its first position. The plugs and key stay seated. | The root turns white, cracks or keeps a bend. |
| Put a short strip of tape around the scrap | The bundle stays in its seat while you work. | The pad misses the bundle or the wall mount moves. |
| Remove the scrap from the front | It comes out without force when you lift the tab. | The braid pulls a strand or the jacket has a mark. |
| Feed and remove each guide with a short sleeve | It slides freely through the braid. You can remove it by hand. | It catches, escapes into the sleeve or needs force. |

If a test fails, keep the short sample. Record the outside diameter, the part, the print settings and the point where it failed. Empty the jaws after use.
