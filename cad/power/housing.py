"""FDM housing study for an intact Anker Nano A1653.
Derived from the ZapWizard unfinished shell, Joshua Driggs, CC BY-NC-SA 4.0.
All lengths in mm. Uses numpy, trimesh and manifold3d. No electronics required.
"""
from pathlib import Path
import numpy as np
import manifold3d as md
import trimesh

HERE = Path(__file__).resolve().parent
PRINT = HERE.parents[1] / "print" / "stl"
M = md.Manifold
CENTER = 6.0
DECK = 52.4
BANK = (77.0, 36.8, 25.0)
SOCKET = (-29.8, -53.29, 57.8)
WINDOW = (13, 7)
RADIUS = 1.8
STRAPS = (-23, 23)


def block(x, y, z, width, depth, height):
    return M.cube([width, depth, height]).translate([x-width/2, y-depth/2, z])


def rounded(x, y, z, w, d, h, r):
    cores = [M.cylinder(h, r, circular_segments=40).translate([x+i*(w/2-r), y+j*(d/2-r), z])
             for i in (-1, 1) for j in (-1, 1)]
    return M.batch_hull(cores)


def solid(mesh):
    obj = M(md.Mesh(np.array(mesh.vertices, dtype=np.float32), np.array(mesh.faces, dtype=np.uint32)))
    if obj.status() != md.Error.NoError:
        raise ValueError(obj.status())
    return obj


def triangles(obj):
    raw = obj.to_mesh()
    return trimesh.Trimesh(raw.vert_properties[:, :3], raw.tri_verts, process=False)


def original(name):
    mesh = trimesh.load_mesh(PRINT / ("3D Printed__3D," + name + ".stl"))
    if not mesh.is_volume:
        # The original front contains two pairs of redundant triangles.
        mesh = max(mesh.split(only_watertight=False), key=lambda s: len(s.faces))
    if not mesh.is_volume:
        raise ValueError("Check input shell topology")
    return solid(mesh)


def dock():
    # Coordinates are (X - CENTER, -Z, Y) in the source STEP assembly.
    # Keep a continuous insulating floor over the original wrist liner.
    body = rounded(0, 0, 46.7, 85, 46, DECK-46.7, 3)
    for sign in (-1, 1):
        # Extend only at the rim where the curved shell recedes.
        body += block(0, sign*20.8, 41.5, 80, 4.4, 6)
        body += block(0, sign*16, 44.6, 82, 6, 3)
    # Low end stops leave the side USB socket and button accessible.
    body += rounded(0, 0, DECK-1, 85, 46, 6.2, 3)
    body -= block(0, 0, DECK, 79, 39, 20)
    for sign in (-1, 1):
        # Raised guides with slots for two hook-and-loop straps.
        body += rounded(0, sign*21.25, DECK-0.8, 78, 3.5, 13, 1.4)
    for x in STRAPS:
        body -= block(x, 0, DECK-1.6, 13, 50, 5)
    return body


def rear():
    back = original("Back").rotate((0, 0, 180)).translate((95.896-CENTER, 0, 0))
    # Clear the old reel housing from the pocket and strap passages.
    mod = back - rounded(0, 0, DECK-2, 84.9, 45.9, 25, 3)
    mod += dock()
    return mod.rotate((0, 0, 180)).translate((95.896-CENTER, 0, 0))


def front():
    # Convert the port axis to the native STL coordinate system.
    x, y, z = SOCKET
    cut = rounded(95.848-x, -y, z+0.2, *WINDOW, 40, RADIUS).rotate((-90, 0, 0))
    return original("Front") - cut


def coupons():
    # Print the working surfaces flat before committing to either whole shell.
    bottom = DECK - 3.6
    tray = (dock() ^ block(0, 0, bottom, 90, 50, 25)).translate((0, 0, -bottom))
    ring = rounded(0, 0, 0, 25, 16, 3, 3) - rounded(0, 0, -1, *WINDOW, 5, RADIUS)
    return tray, ring


def export(obj, name):
    parts = sorted(obj.decompose(), key=lambda s: -s.volume())
    print(name, [(round(p.volume(), 4), p.num_tri()) for p in parts[:12]])
    if len(parts) != 1:
        raise ValueError("Detached geometry in " + name)
    mesh = triangles(obj)
    mesh.export(HERE / (name + ".stl"))
    check = trimesh.load_mesh(HERE / (name + ".stl"))
    print(name, check.is_volume, check.extents.round(3), len(check.split(only_watertight=False)))
    if not check.is_volume or len(check.split(only_watertight=False)) != 1:
        raise ValueError("Invalid STL export")


if __name__ == "__main__":
    tray, ring = coupons()
    export(tray, "dock-test")
    export(ring, "usb-test")
    export(block(0, 0, 0, *BANK), "a1653-gauge")
    export(front(), "front-usbc")
    export(rear(), "back-a1653")
