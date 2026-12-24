"""Sample the insertion of the carrier and gauge into the empty printed front.
Dependencies: numpy, trimesh, python-fcl. All measurements in mm.
"""
from pathlib import Path

import fcl
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
FRONT = HERE.parents[1] / "print/stl/3D Printed__3D,Front.stl"
# Translation toward GPIO, height above seat, tilt about X in degrees.
PATH = [(28, 110, 25), (28, 45, 25), (15, 16, 25), (7, 7, 10), (0, 3, 0), (0, 0, 0)]
PIVOT = np.array([40, 30, 0])


def body(mesh):
    model = fcl.BVHModel()
    model.beginModel(len(mesh.faces), len(mesh.vertices))
    model.addSubModel(mesh.vertices, mesh.faces)
    model.endModel()
    return fcl.CollisionObject(model)


def block(low, high):
    return trimesh.creation.box(extents=np.subtract(high, low)).apply_translation(np.add(low, high) / 2)


def assembly():
    frame = trimesh.load_mesh(HERE / "pi4b-carrier.stl")
    if not frame.is_volume or len(frame.split()) != 1 or frame.euler_number != -18:
        raise ValueError("Check frame topology")
    pi = trimesh.load_mesh(HERE / "pi4b-fit-gauge.stl").apply_translation([-3, -3.5, 2.2])
    pieces = [
        frame, pi,
        block((4.5, 46.5, -0.8), (55, 51.5, 2.2)),  # GPIO
        block((-3, 17.5, 0.95), (13, 31.5, 2.2)),  # microSD
    ]
    for x in (0.5, 58.5):
        for y in (0, 49):
            for r, h, z in [(2.6, 1.3, -0.25), (2.7, 2.6, 5.1)]:
                pieces.append(trimesh.creation.cylinder(radius=r, height=h).apply_translation([x, y, z]))
    return body(trimesh.util.concatenate(pieces))


def check():
    shell = trimesh.load_mesh(FRONT)
    # Align the four screw bosses on the original print with the carrier.
    shell.apply_transform([[-1, 0, 0, 133.848], [0, -1, 0, 53],
                           [0, 0, 1, 58.69], [0, 0, 0, 1]])
    fixed, moving = body(shell), assembly()

    def collision(offset, height, angle):
        c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
        rotation = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
        shift = PIVOT + [0, offset, height] - rotation @ PIVOT
        moving.setTransform(fcl.Transform(rotation, shift))
        return fcl.collide(fixed, moving, fcl.CollisionRequest(), fcl.CollisionResult())

    if not collision(0, 8, 0):
        raise ValueError("Expected the front lip to obstruct a straight insertion")
    for start, end in zip(PATH, PATH[1:]):
        for pose in np.linspace(start, end, 151):
            if collision(*pose):
                raise ValueError(f"Shell collision at {pose}")
    print("751 distinct poses clear in empty front shell")


if __name__ == "__main__":
    check()
