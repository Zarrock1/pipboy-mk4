"""Fit, top access and opening sweep of the power cassette. Units: mm."""
import runpy
import sys

import fcl
import numpy as np
import trimesh

import cassette as c
import housing as h
from check_fit import body, gap, mesh


def original(name):
    part = trimesh.load_mesh(h.PRINT / ("3D Printed__3D," + name + ".stl"))
    return part.apply_transform([[-1, 0, 0, 95.896], [0, 0, 1, 0],
                                 [0, 1, 0, 0], [0, 0, 0, 1]])


def clearance(a, b):
    return fcl.distance(a, b, fcl.DistanceRequest(), fcl.DistanceResult())


def sweep(tub, lid):
    # Revolute axis from the 6 mm hinge pin. Enclose both rear links
    # in a slightly larger common cylinder for a conservative check.
    links = trimesh.creation.cylinder(radius=16.5, height=74, sections=128)
    links.apply_transform([[0, 0, 1, 74.2], [1, 0, 0, 36.57],
                           [0, 1, 0, 48.24], [0, 0, 0, 1]])
    rear = body(trimesh.util.concatenate([original("Back"), original("Back,Inside"), links]))
    fixed = body(trimesh.util.concatenate([tub, lid]))
    pivot = np.array([0, 19.886, 54.004])
    closest = np.inf
    for angle in range(91):
        co, si = np.cos(np.radians(angle)), np.sin(np.radians(angle))
        rotation = np.array([[1., 0, 0], [0, co, -si], [0, si, co]])
        rear.setTransform(fcl.Transform(rotation, pivot - rotation @ pivot))
        closest = min(closest, clearance(fixed, rear))
        if closest <= 1:
            raise ValueError(f"Check clearance to cassette at {angle} degrees")
    print(f"Added parts to swinging back, 0..90 degrees: {closest:.3f} mm minimum")


def check():
    plate = trimesh.load_scene(h.HERE / "cassette-trial.3mf")
    pieces = list(plate.dump())
    if len(pieces) != 3 or plate.units not in ("mm", "millimeter"):
        raise ValueError("Check trial plate units and object count")
    np.testing.assert_allclose(plate.extents, [144.8, 153, 25], atol=.001)
    for i, part in enumerate(pieces):
        if not part.is_volume or abs(part.bounds[0, 2]) > .001:
            raise ValueError("Check trial plate mesh and bed contact")
        for other in pieces[:i]:
            gap("Trial object spacing", body(part), other, 7.99)
    shell = mesh("front-cassette").apply_transform([
        [-1, 0, 0, 95.848], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    lid = mesh("cassette-lid").apply_translation([0, 0, c.SEAT])
    test = mesh("cassette-test").apply_translation([0, 0, c.FLOOR-2.6])
    tub = h.triangles(c.build())
    bank = mesh("a1653-gauge")
    np.testing.assert_allclose(bank.extents, h.BANK, atol=1e-4)
    bank.apply_translation(c.BANK_POS)
    lead = h.triangles(c.loom())
    fixed = body(shell)
    gap("A1653 to floor", fixed, bank, .59)
    gap("A1653 to lid", body(lid), bank, 1.39)
    gap("Harness to case", fixed, lead, 1.19)
    gap("Harness to lid", body(lid), lead, 5.79)
    gap("Tub to wrist liner", body(original("Front,Inside")), tub, 4)
    gap("A1653 to test floor", body(test), bank, .59)
    # The plug shoulder normally seats on the mock socket. Lift for a gap check.
    gap("Harness above test socket", body(test), lead.copy().apply_translation([0, 0, .1]), .09)
    moving = body(trimesh.util.concatenate([bank, lead]))
    for step in range(41):
        moving.setTransform(fcl.Transform(np.eye(3), np.array([0., 0., step])))
        if fcl.collide(fixed, moving, fcl.CollisionRequest(), fcl.CollisionResult()):
            raise ValueError(f"Interference at {step} mm lift")
    print("Battery and lead clear the open top in 41 positions.")
    sweep(tub, lid)


def pi_and_display():
    # Run the existing insertion paths against the replacement front.
    import check_insertion
    spi = h.HERE.parent / "spi28"
    previous = check_insertion.FRONT
    sys.path.insert(0, str(spi))
    try:
        check_insertion.FRONT = h.HERE / "front-cassette.stl"
        check_insertion.check()
        runpy.run_path(str(spi / "check_fit.py"))["check"]()
    finally:
        check_insertion.FRONT = previous
        sys.path.remove(str(spi))


if __name__ == "__main__":
    check()
    pi_and_display()
