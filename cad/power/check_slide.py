"""Clearance and motion checks for front-slide.stl, in assembly mm."""
import math
import runpy
import sys

import fcl
import numpy as np
import trimesh

import cassette as c
import housing as h
import slide as s
from check_cassette import original, sweep
from check_fit import mesh, body, gap
import check_insertion as insertion


def travel(label, fixed, part, step, count):
    moving = body(part)
    for i in range(count):
        moving.setTransform(fcl.Transform(np.eye(3), np.multiply(step, i)))
        if fcl.collide(fixed, moving, fcl.CollisionRequest(), fcl.CollisionResult()):
            raise ValueError(f"{label}: blocked at step {i}")
    print(f"{label}: {count} poses clear")


def displaced(lid, amount):
    # Prescribed travel only. Keep the hook rigid, approximate a deflected
    # spring by a smooth bend. This does not predict forces or fatigue.
    bent = lid.copy()
    x, y, _ = bent.vertices.T
    leaf = (x > 11) & (y < -58.0)
    t = np.clip((x[leaf]-11)/28, 0, 1)
    bent.vertices[leaf, 1] += amount * t*t*(3-2*t)
    return bent


def track_check(front, bank, cable):
    lid = mesh("slide-lid").apply_translation([0, 0, s.Z+.2])
    sample = mesh("rail-test").apply_translation([0, 0, s.Z-3])
    gap("Tracks to centred lid", body(front), lid, .19)
    gap("Battery to centred lid", body(lid), bank, 1.59)
    gap("Power lead to centred lid", body(lid), cable, 5.99)
    parked = body(lid.copy().apply_translation([1.2, 0, 0]))
    if not fcl.collide(body(sample), parked, fcl.CollisionRequest(), fcl.CollisionResult()):
        raise ValueError("Free travel with the catch still engaged")
    outside = [original("Back"), original("Back,Inside")]
    # Envelope of selection wheel and shaft in the assembled position.
    wheel = h.triangles(c.rect(76, -28, 102, 11, 51, 77))
    fixed = body(trimesh.util.concatenate([front, bank, cable, wheel, *outside]))
    for d in np.linspace(0, s.RELEASE, 22):
        if fcl.collide(fixed, body(displaced(lid, d)), fcl.CollisionRequest(), fcl.CollisionResult()):
            raise ValueError(f"Blocked release at {d} mm")
    released = displaced(lid, s.RELEASE)
    travel("Track coupon", body(sample), released, [.5, 0, 0], 201)
    travel("Lid, catch depressed", fixed, released, [.5, 0, 0], 33)
    travel("Lid past the end stop", fixed, lid.copy().apply_translation([16, 0, 0]),
           [.5, 0, 0], 169)
    travel("Lift battery and lead", body(front), trimesh.util.concatenate([bank, cable]),
           [0, 0, 1.], 41)
    sweep(h.triangles(s.add_tracks(c.build())), lid)


def controls(front, liner):
    fixed = body(front)
    assemblies = []
    for x, z in s.ENCODERS:
        # 17 x 17 mm, 14 deep including rear wiring. Ignore intentional
        # face contact by leaving 0.1 mm at the panel seating surface.
        package = c.rect(-8.5, -8.5, 8.5, 8.5, -s.WALL-14, -s.WALL-.1)
        package += c.cylinder(0, 0, -s.WALL-.5, 3.5, 7.5)
        part = h.triangles(s.face(x, s.PANEL, z, package))
        gap(f"Encoder {x} to liner", body(liner), part, 14)
        travel(f"Encoder {x} from inside", fixed, part, [0, .5, 0], 81)
        assemblies.append(part)
        # Rotational hull for the full knob with 0.8 mm of push travel.
        rot = h.triangles(s.face(x, s.PANEL, z, c.cylinder(0, 0, 6.6, 9.5, 12.8)))
        gap(f"Knob {x} to front", fixed, rot, 6.5)
        assemblies.append(rot)
    gap("Between rotating knobs", body(assemblies[1]), assemblies[3], 7)
    return assemblies


def vent_path(front, liner, bank, lead):
    # A 2 mm diameter witness along one open route. No flow rate is inferred.
    waypoints = [(-12.5, -80, -23.5), (-12.5, -53, -23.5), (-10, -46, -9),
                 (-10, -43, 10), (-10, -41.7, 21), (-10, -41.7, 31),
                 (-10, -47, 44), (-10, -46.6, 64), (-10, -46.6, 91)]
    balls = [h.M.sphere(1, circular_segments=32).translate(p) for p in waypoints]
    tube = h.triangles(h.M.batch_boolean([h.M.batch_hull([a, b])
                       for a, b in zip(balls, balls[1:])], h.md.OpType.Add))
    lid = mesh("slide-lid").apply_translation([0, 0, s.Z])
    cooler = h.triangles(h.block(-11.75, -48.24, 17.5, 14, 8.5, 14))
    fixed = body(trimesh.util.concatenate([front, liner, bank, lead, lid, cooler]))
    gap("Vent route to walls and power assembly", fixed, tube, .35)
    tube.apply_transform([[1, 0, 0, 38], [0, 0, -1, 53], [0, 1, 0, 58.69], [0, 0, 0, 1]])
    gap("Vent route to Pi and carrier", insertion.assembly(), tube)


def cooled_assembly(front, liner, parts):
    # CPU top from Pi CAD (x=29.25, y=32, z=4 in board coordinates).
    sink = h.triangles(h.block(-11.75, -48.24, 17.5, 14, 8.5, 14))
    gap("14 x 14 x 8.5 cooler to wrist liner", body(liner), sink, 5.4)
    # Rigidly move the added heatsink in the same coordinates as the Pi carrier.
    to_carrier = [[1, 0, 0, 38], [0, 0, -1, 53], [0, 1, 0, 58.69], [0, 0, 0, 1]]
    fixed = body(trimesh.util.concatenate([front, *parts]).apply_transform(to_carrier))
    installed = body(trimesh.util.concatenate(parts).apply_transform(to_carrier))
    cooler = body(sink.apply_transform(to_carrier))
    pi = insertion.assembly()
    for start, end in zip(insertion.PATH, insertion.PATH[1:]):
        for offset, height, angle in np.linspace(start, end, 151):
            co, si = math.cos(math.radians(angle)), math.sin(math.radians(angle))
            r = np.array([[1., 0, 0], [0, co, -si], [0, si, co]])
            t = fcl.Transform(r, insertion.PIVOT+[0, offset, height]-r@insertion.PIVOT)
            for moving, obstacle in [(cooler, fixed), (pi, installed)]:
                moving.setTransform(t)
                if fcl.collide(moving, obstacle, fcl.CollisionRequest(), fcl.CollisionResult()):
                    raise ValueError(f"Cooling or encoder interference: {offset}, {height}, {angle}")
    print("751 poses clear with the heatsink and both encoders")
    spi = h.HERE.parent / "spi28"
    previous = insertion.FRONT
    sys.path.insert(0, str(spi))
    try:
        insertion.FRONT = h.HERE / "front-slide.stl"
        insertion.check()
        runpy.run_path(str(spi / "check_fit.py"))["check"]()
    finally:
        insertion.FRONT = previous
        sys.path.remove(str(spi))


def check():
    mesh("encoder-fit")
    for name in ("dial", "dial-60", "dial-64"):
        mesh(name)
    kit = trimesh.load_scene(h.HERE / "slide-trial.3mf")
    pieces = list(kit.dump())
    if len(pieces) != 5 or kit.units not in ("mm", "millimeter"):
        raise ValueError("Check trial plate units or count")
    for i, part in enumerate(pieces):
        if not part.is_volume or abs(part.bounds[0, 2]) > .001:
            raise ValueError("Check trial part volume or bed contact")
        for other in pieces[:i]:
            gap("Trial spacing", body(other), part, 5)
    print("3MF dimensions:", kit.extents.round(2))
    shell = mesh("front-slide").apply_transform([
        [-1, 0, 0, 95.848], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    liner = original("Front,Inside")
    bank = mesh("a1653-gauge").apply_translation(c.BANK_POS)
    lead = h.triangles(c.loom())
    fixed = body(shell)
    gap("A1653 to floor", fixed, bank, .59)
    gap("Lead to front", fixed, lead, 1.19)
    for x in s.VENTS:
        probe = h.triangles(s.face(x, -54, -23.5, h.rounded(0, 0, 0, 2, 8, 25, .96)))
        gap(f"Inlet at {x}", fixed, probe, .48)
    vent_path(shell, liner, bank, lead)
    track_check(shell, bank, lead)
    devices = controls(shell, liner)
    cooled_assembly(shell, liner, devices)


if __name__ == "__main__":
    check()
