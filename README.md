# Loom Service

Build an automotive wiring loom above a clear workbench. These printable fixtures fit the **Beta C45PRO DW** wall from the front. Pull wire from a reel, hold a connector while you pin it and lift a finished branch off the wall.

![A six-way connector and two wire branches on the Beta wall](docs/Guides/Loom/Board.png)

## Start with one mount

Print the [mount in 3MF](docs/Print/Mount.3mf) or [STL](docs/Print/Mount.stl) to check your panel before you print a complete station. You get one base, one key and two split plugs.

1. Put the flat back against the panel with the holes at the top. Keep the elongated hole on your right.
2. Leave one unused panel hole between the plugs. Push both plugs in from the front.
3. Check that the base sits flat and stays in place. If it rocks or pulls free easily, stop here and check the fit.

Want to try the heads too? The [fork trial](docs/Print/Fork_trial.3mf) includes that same mount, three heads and a bridge. Its eight pieces let you [swap heads on one base](docs/Guides/Forks/README.md#fit-to-the-panel). To put all three heads on the wall at once, print two more mounts.

## Choose a job

| At the bench | Start here |
| --- | --- |
| Feed wire, braid or heat shrink | [Choose a 32 or 64 mm reel and fit the brake](docs/Guides/Spools/START.md) |
| Hold a connector while you work | [Fit the rotating clamp or upgrade the carrier](docs/Guides/Clamp/START.md) |
| Lay out a branch | [Route six leads into two branches](docs/Guides/Loom/START.md) |
| Wrap a junction or fit braid | [Use the hold-downs and braid guides](docs/Guides/Loom/Hold.md) |
| Twist two wires by hand | [Print the twister with two mounts](docs/Print/Turn_set.3mf) or [reuse two bases](docs/Print/Turn_trial.3mf) |
| Keep tape within reach | [Start with the holder](docs/Guides/Tape.md) |

[All print plates](docs/Print/) · [Individual parts](docs/Parts/) · [Assembly guides](docs/Guides/)

## Print settings

Open a 3MF **as a project** in Bambu Studio. Choose any two colors for the main and accent filaments. Match them to your AMS spools. The projects use X2D settings with 0.4 mm nozzles and Generic PETG. Check your printer, plate and material settings before slicing. For one color, choose the STL.

Keep the supplied orientation and print at 100% in millimeters. Start with 0.16 mm layers, four walls and 35% gyroid infill. Check the first layer around the plug slots. The old clamp repair pad has a local support setting.

These are workshop prototypes. [Digital checks](docs/Guides/Loom/Checks.md) cover geometry and slicing. Test the fit on your own panel and use scrap wire first. Both tape cutters include a blunt test insert. Use it for the first assembly and fit checks.

## Work on the designs

Download the repository and open [docs/index.html](docs/index.html) locally to use the library offline. The [build guide](Design/README.md) explains how to change one part and regenerate all affected plates. The [project vision](VISION.md) describes the scope.

🧶 Built with [Visionairy](https://github.com/3rd-Eden/visionairy)
