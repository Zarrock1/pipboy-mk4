"""Verify exported meshes and static clearances, in mm. Needs python-fcl."""
import sys
import fcl
import numpy as np
import trimesh
import housing as h

sys.path.insert(0, str(h.HERE.parent / "pi4-fit"))
from check_insertion import body


def mesh(name):
    part = trimesh.load_mesh(h.HERE / (name + ".stl"))
    if not part.is_volume or len(part.split(only_watertight=False)) != 1:
        raise ValueError(f"Bad mesh: {name}")
    return part


def gap(name, fixed, moving, minimum=0):
    d = fcl.distance(fixed, body(moving), fcl.DistanceRequest(), fcl.DistanceResult())
    print(f"{name}: {d:.3f} mm")
    if d <= minimum:
        raise ValueError(f"Insufficient clearance: {name}")


def local(part):
    # Bring a native rear STL to the coordinate system of dock().
    return part.apply_transform([[-1, 0, 0, 95.896 - h.CENTER], [0, -1, 0, 0],
                                 [0, 0, 1, 0], [0, 0, 0, 1]])


def check():
    tray = mesh("dock-test")
    ring = mesh("usb-test")
    rear = local(mesh("back-a1653"))
    front = mesh("front-usbc")
    bank = mesh("a1653-gauge")
    np.testing.assert_allclose(bank.extents, h.BANK, atol=1e-4)
    liner = trimesh.load_mesh(h.PRINT / "3D Printed__3D,Back,Inside.stl")
    gap("Added holder to original inner liner", body(local(liner)), h.triangles(h.dock()), .6)
    tray.apply_translation([0, 0, h.DECK - 3.6])
    bank.apply_translation([0, 0, h.DECK + .6])
    for label, item in [("Rear", rear), ("Coupon", tray)]:
        fixed = body(item)
        gap(label + " to battery", fixed, bank, .59)
        for side in (-1, 1):
            # Reserve an envelope on either end; no dimensioned drawing of the receptacle.
            plug = h.block(side * (h.BANK[0]/2 + 15), 0, 61, 30, 30, 9)
            gap(f"{label} to end plug {side}", fixed, h.triangles(plug))
        for x in h.STRAPS:
            path = h.block(x, 0, h.DECK - 1.3, 10, 49, 1)
            for side in (-1, 1):
                path += h.block(x, side * 24, h.DECK - 1.3, 10, 1, 29)
            gap(f"{label} to strap at {x}", fixed, h.triangles(path), .29)

    # Straight cable overmould, including both ends of the passage.
    x, y, z = h.SOCKET
    front.apply_transform([[-1, 0, 0, 95.848], [0, 0, 1, 0],
                           [0, 1, 0, 0], [0, 0, 0, 1]])
    plug = h.triangles(h.block(x, y, z, 11.5, 5, 39))
    gap("USB-C to front", body(front), plug, .45)
    gap("USB-C to ring", body(ring), h.triangles(h.block(0, 0, -1, 11.5, 5, 5)), .45)
    print("All five meshes closed. Static checks passed.")


if __name__ == "__main__":
    check()
