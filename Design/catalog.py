"""One definition for every printed item. Repeated names are physical copies."""

import wall, forks, clamp, spools, payout, loom, hold, braid, pair, tape_press, pull_cut


def components():
    return {
        "Plug": wall.plug,
        "Base": wall.plate,
        "Key": wall.key,
        "Open": forks.fork("Open"),
        "Closed": forks.fork("Closed"),
        "Retaining": forks.fork("Retaining"),
        "Bridge": forks.cap,
        "Branch": loom.branch(),
        "Hold_down": hold.head(),
        "Braid_small": braid.guide("Small"),
        "Braid_large": braid.guide("Large"),
        **pair.models(),
        **tape_press.models(),
        **pull_cut.models(),
        "Comb": loom.comb(),
        "Former": loom.former(),
        "Adapter": clamp.hub,
        "Carrier": clamp.frame.rotate((0, 90, 0)),
        "Keeper": clamp.catch,
        "Washer": clamp.washer,
        "Nut": clamp.nut,
        "Thumbwheel": clamp.bolt,
        "Click_pad": clamp.click_pad(),
        "Pad": clamp.shoe,
        "Pad_clip": clamp.latch,
        "Nut_sleeve": clamp.sleeve,
        "Tape_holder": wall.tape(19),
        "Lock_cap": spools.springcap(),
        "Plain_clip": spools.clip44().rotate((0, 0, 130)),
        "Release": spools.tool,
        "Arm_65": spools.arm(),
        "Brake_arm": payout.brake_arm(),
        "Park_8": payout.park(32),
        "Park_46": payout.park(64),
        "Drop_key": spools.pin(),
        **{f"Guide_{w}": wall.guide(w, 8 if w >= 16 else 6) for w in [8, 30, 46, 62]},
        **{f"Drum_{w}": payout.drum(w) for w in [32, 64]},
        **{f"Backplate_{w}": spools.plate(w) for w in [32, 64]},
    }


guides = ["Braid_small", "Braid_large"]
turn = [
    "Turn_wheel",
    "Turn_bearing",
    "Turn_anchor",
    "Turn_spindle",
    "Turn_park",
    "Turn_pin",
]
mount = ["Base", "Key", "Plug", "Plug"]
spring = ["Adapter", "Carrier", "Keeper", "Washer"]
loom_parts = ["Branch", "Comb", "Former"] + mount * 3
repair = ["Nut_sleeve", "Pad", "Pad_clip"]
clamp_parts = spring + ["Thumbwheel", "Click_pad"]
retrofit = ["Lock_cap", "Plain_clip", "Release"]


def station(w, g):
    return (
        [f"Drum_{w}", retrofit[0], f"Backplate_{w}"]
        + ["Arm_65", "Brake_arm"]
        + ["Drop_key"] * 2
        + [f"Guide_{g}", f"Park_{g}"]
        + ["Plug"] * 6
        + [retrofit[2]]
    )


holder = ["Tape_holder", "Plug", "Plug"]
press = tape_press.parts + ["Plug"] * 4
pull = pull_cut.parts + ["Plug"] * 4

plates = {
    "32_station": station(32, 8),
    "64_station": station(64, 46),
    "Retrofit": retrofit,
    "Brake_32": ["Drum_32", "Brake_arm", "Park_8"],
    "Brake_64": ["Drum_64", "Brake_arm", "Park_46"],
    "Tape": holder,
    "Tape_cut": press,
    "Tape_set": holder + press,
    "Pull_cut": pull,
    "Pull_set": holder + pull,
    "Tape_park": ["Tape_rack", "Plug", "Plug"],
    "Fork_trial": ["Open", "Closed", "Retaining", "Bridge"] + mount,
    "Clamp_with_base": clamp_parts + mount,
    "Clamp_only": clamp_parts,
    "Spring_upgrade": spring,
    "Clamp_update": ["Carrier", "Click_pad"],
    "Clamp_repair": repair,
    "Mount": mount,
    "Loom_kit": loom_parts,
    "Harness": clamp_parts + mount + loom_parts,
    "Hold_trial": ["Hold_down"] + guides,
    "Hold_pair": ["Hold_down"] * 2 + mount * 2,
    "Branch_set": ["Hold_down"] * 3 + mount * 3 + guides,
    "Braid_guides": guides,
    "Turn_trial": turn,
    "Turn_set": turn + mount * 2,
}
