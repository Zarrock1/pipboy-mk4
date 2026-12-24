"""Run after display.py. Requires trimesh, numpy, python-fcl and a checked out print/stl front."""
import sys
import fcl
import numpy as np
import trimesh
import display as d

sys.path.insert(0, str(d.HERE.parent / "pi4-fit"))
from check_insertion import FRONT, PATH, PIVOT, assembly, body


def mesh(name):
    obj = trimesh.load_mesh(d.HERE / (name + ".stl"))
    if not obj.is_volume or len(obj.split()) != 1:
        raise ValueError(f"Bad mesh: {name}")
    return obj


def check():
    kit = trimesh.load_mesh(d.HERE / "print-kit.stl")
    if len(kit.split()) != 5 or not kit.is_volume:
        raise ValueError("Check print-kit.stl")
    shell = trimesh.load_mesh(FRONT)
    shell.apply_transform([[-1, 0, 0, 133.848], [0, -1, 0, 53],
                           [0, 0, 1, 58.69], [0, 0, 0, 1]])
    x, y, z = d.ORIGIN
    z += 2.69
    face = mesh("bezel").apply_translation([x, y, z])
    module = mesh("dummy").apply_translation([x, y, z + d.SEAT - d.GLASS])
    clips = []
    for side in (-1, 1):
        for sign in (-1, 1):
            clips.append(mesh("clip").apply_transform([
                [-sign, 0, 0, x + side*d.STUD_X[sign]],
                [0, sign, 0, y + sign*d.STUD_Y],
                [0, 0, -1, z + d.LIMIT], [0, 0, 0, 1]]))
    fixed = body(shell)
    for name, part in [("bezel", face), ("module", module), ("clips", trimesh.util.concatenate(clips))]:
        dist = fcl.distance(fixed, body(part), fcl.DistanceRequest(), fcl.DistanceResult())
        print(f"{name} to shell: {dist:.3f} mm")
        if dist <= 0:
            raise ValueError(name)
    mounted = body(trimesh.util.concatenate([face, module, *clips]))
    pi = assembly()
    for a, b in zip(PATH, PATH[1:]):
        for offset, height, angle in np.linspace(a, b, 151):
            c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
            rot = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
            shift = PIVOT + [0, offset, height] - rot @ PIVOT
            pi.setTransform(fcl.Transform(rot, shift))
            if fcl.collide(mounted, pi, fcl.CollisionRequest(), fcl.CollisionResult()):
                raise ValueError(f"Pi collision at {offset}, {height}, {angle}")
    dist = fcl.distance(mounted, pi, fcl.DistanceRequest(), fcl.DistanceResult())
    print(f"751 poses clear. Installed Pi and carrier to display assembly: {dist:.3f} mm")


if __name__ == "__main__":
    check()
