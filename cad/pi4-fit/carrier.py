"""Pi 4 B trial carrier in mm. Requires cadquery-ocp-novtk 8.0.1.1.0.
Mounting datums from Joshua Driggs (ZapWizard), Pip-Boy Unfinished,
CC BY-NC-SA 4.0. This adapter replaces the old board in the front shell.
"""
import io
import math
from pathlib import Path

from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakePrism
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt, gp_Vec
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer
from OCP.StlAPI import StlAPI_Writer

# XY on the print bed. Assembly coordinates are (x - 38, z - 58.69, 53 - y).
CASE = [(-10.676, 22.03), (-0.676, 57.03), (88.324, 4.03), (88.324, 57.03)]
PI = [(0.5, 0), (0.5, 49), (58.5, 0), (58.5, 49)]
BASE, HEIGHT = 1.4, 2.2
RADIUS = 3.2


def disk(pt, radius, bottom, top):
    axis = gp_Ax2(gp_Pnt(*pt, bottom), gp_Dir(0, 0, 1))
    return BRepPrimAPI_MakeCylinder(axis, radius, top - bottom).Shape()


def bar(a, b, radius):
    length = math.dist(a, b)
    nx = (a[1] - b[1]) * radius / length
    ny = (b[0] - a[0]) * radius / length
    path = BRepBuilderAPI_MakePolygon()
    for (x, y), sign in [(a, 1), (a, -1), (b, -1), (b, 1)]:
        path.Add(gp_Pnt(x + sign * nx, y + sign * ny, 0))
    path.Close()
    face = BRepBuilderAPI_MakeFace(path.Wire()).Face()
    return BRepPrimAPI_MakePrism(face, gp_Vec(0, 0, BASE)).Shape()


def boolean(op, body, tool):
    result = op(body, tool)
    result.SimplifyResult()
    if not result.IsDone():
        raise ValueError("Boolean operation failed")
    return result.Shape()


def build_carrier():
    a, b, c, d = CASE
    p, q, r, s = PI
    # The left rail skirts microSD. The lower rail clears the GPIO tails
    # and leaves a pass-through next to the stock LCD backplate boss.
    paths = [
        [p, r, c, d, (58.5, 57.03), (46, 57.03), (38, 65.5), (31, 65.5),
         (12, 61.5), b, q, (0.5, 39), (17.5, 35), (17.5, 14),
         (0.5, 10), p],
        [a, (-6, 18), (-5.5, 16), (-3.5, 12), (0.5, 10)],
        [r, s, (58.5, 57.03)],
    ]
    nodes = {p}
    body = disk(p, RADIUS, 0, BASE)
    for path in paths:
        width = {a: 2.0, r: 2.9}.get(path[0], RADIUS)
        for start, end in zip(path, path[1:]):
            body = boolean(BRepAlgoAPI_Fuse, body, bar(start, end, width))
            for pt in (start, end):
                if pt not in nodes:
                    body = boolean(BRepAlgoAPI_Fuse, body, disk(pt, RADIUS if pt in CASE else width, 0, BASE))
                    nodes.add(pt)
    for pt in PI:
        body = boolean(BRepAlgoAPI_Fuse, body, disk(pt, 2.9, BASE, HEIGHT))
        body = boolean(BRepAlgoAPI_Cut, body, disk(pt, 2.8, -1, 0.4))
    for pt in PI + CASE:
        body = boolean(BRepAlgoAPI_Cut, body, disk(pt, 1.45, -1, HEIGHT + 1))
    if not BRepCheck_Analyzer(body).IsValid():
        raise ValueError("Invalid solid")
    return body


def save_step(shape, filename):
    writer, data = STEPControl_Writer(), io.BytesIO()
    if writer.Transfer(shape, STEPControl_AsIs) != IFSelect_RetDone:
        raise ValueError("STEP transfer failed")
    if writer.WriteStream(data) != IFSelect_RetDone:
        raise ValueError("STEP write failed")
    filename.write_bytes(b"\n".join(line.rstrip() for line in data.getvalue().splitlines()) + b"\n")


def save_stl(shape, filename):
    mesh = BRepMesh_IncrementalMesh(shape, 0.03, False, 0.14, True)
    writer, data = StlAPI_Writer(), io.BytesIO()
    writer.ASCIIMode = False
    if not mesh.IsDone() or not writer.Write(shape, data):
        raise ValueError("STL export failed")
    filename.write_bytes(data.getvalue())


if __name__ == "__main__":
    carrier = build_carrier()
    directory = Path(__file__).parent
    save_step(carrier, directory / "pi4b-carrier.step")
    save_stl(carrier, directory / "pi4b-carrier.stl")
