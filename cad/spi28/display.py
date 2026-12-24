"""FDM fit prototype for the TZT 2.8 inch SPI board. Dimensions in mm.
Original shell by Joshua Driggs (ZapWizard), CC BY-NC-SA 4.0.
Run with cadquery-ocp-novtk 8.0.1.1.0, alongside ../pi4-fit/carrier.py.
"""
import sys
from pathlib import Path
from OCP.BRep import BRep_Builder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon, BRepBuilderAPI_Transform
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakePrism
from OCP.gp import gp_Pnt, gp_Trsf, gp_Vec
from OCP.TopoDS import TopoDS_Compound

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pi4-fit"))
from carrier import boolean, disk, save_step, save_stl

# The seller gives only the PCB outline. Check the remaining dimensions on delivery.
LENGTH, WIDTH = 81.8, 50.0
PCB, GLASS, SLOT, SOLDER = 1.6, 3.6, 2.4, 1.5
WINDOW_X, WINDOW_Y, OFFSET = 63.0, 45.6, 0.0
FACE, SUPPORT, PAD, CLIP = 1.4, 4.2, 0.2, 1.4
SEAT = FACE + SUPPORT
BACK = SEAT + PCB
LIMIT = BACK + PAD + CLIP
STUD_X, STUD_Y = {-1: 15.0, 1: 25.5}, 29.0
ORIGIN = (42.32, 20.5, -11.54 - FACE)
# Follows the curved recess of the front cover. XY viewed from inside.
QUADRANT = [(0, 36.4), (17, 36.0), (33.4, 35.1), (36.2, 34.6),
            (38.3, 33.3), (39.9, 30.8), (41.9, 21), (43.8, 10), (44.2, 0)]


def rect(x0, y0, x1, y1, low, high):
    return BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, low), gp_Pnt(x1, y1, high)).Shape()


def move(shape, rows):
    t = gp_Trsf()
    t.SetValues(*rows)
    return BRepBuilderAPI_Transform(shape, t, True).Shape()


def mask():
    border = BRepBuilderAPI_MakePolygon()
    half = QUADRANT + [(x, -y) for x, y in reversed(QUADRANT[:-1])]
    for x, y in half + [(-x, y) for x, y in reversed(half[1:-1])]:
        border.Add(gp_Pnt(x, y, 0))
    border.Close()
    plate = BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(border.Wire()).Face(), gp_Vec(0, 0, FACE)).Shape()
    w, h = WINDOW_X / 2, WINDOW_Y / 2
    plate = boolean(BRepAlgoAPI_Cut, plate, rect(OFFSET-w, -h, OFFSET+w, h, -1, FACE+1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 36.6, sy * 15
            ledge = rect(x-1, y-4, x+1, y+4, FACE, SEAT)
            plate = boolean(BRepAlgoAPI_Fuse, plate, ledge)
            hole = disk((sx * STUD_X[sy], sy * STUD_Y), 1.2, -1, FACE+1)
            plate = boolean(BRepAlgoAPI_Cut, plate, hole)
    return plate


def retainer():
    # Flat foot on the print bed. The pilot opens toward the front of the mask.
    end = LIMIT - FACE
    foot = rect(-3.4, -7, 3.4, 3, 0, CLIP)
    leg = rect(-3.4, WIDTH/2 + 0.5 - STUD_Y, 3.4, 3, CLIP, end)
    solid = boolean(BRepAlgoAPI_Fuse, foot, leg)
    # Outer heel catches the case lip, inner toe overlaps the board edge.
    heel = rect(-3.4, 2.8, 3.4, 8.5, 0, LIMIT - SEAT)
    solid = boolean(BRepAlgoAPI_Fuse, solid, heel)
    return boolean(BRepAlgoAPI_Cut, solid, disk((0, 0), 0.85, 0.8, end+1))


def clips():
    # Flip the retainer to put its flat foot behind the PCB.
    return [move(retainer(), [-sign, 0, 0, side*STUD_X[sign], 0, sign, 0, sign*STUD_Y, 0, 0, -1, LIMIT])
            for side in (-1, 1) for sign in (-1, 1)]


def panel():
    a, b = LENGTH/2, WIDTH/2
    pcb = rect(-a, -b, a, b, SEAT, BACK)
    for item in [rect(-35, -25, 35, 25, SEAT-GLASS, SEAT),
                 rect(-16, 5, 14.5, 25, BACK, BACK+SLOT),
                 rect(a-3, -18.5, a, 18.5, BACK, BACK+SOLDER)]:
        pcb = boolean(BRepAlgoAPI_Fuse, pcb, item)
    return pcb


def compound(parts):
    b = BRep_Builder()
    shape = TopoDS_Compound()
    b.MakeCompound(shape)
    for part in parts:
        b.Add(shape, part)
    return shape


def placed(obj):
    x, y, z = ORIGIN
    return move(obj, [1, 0, 0, x-38, 0, 0, 1, z-56, 0, -1, 0, 53-y])


if __name__ == "__main__":
    parts = [mask(), panel(), *clips()]
    gauge = move(parts[1], [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, GLASS-SEAT])
    for name, shape in [("bezel", parts[0]), ("clip", retainer()), ("dummy", gauge)]:
        if not BRepCheck_Analyzer(shape).IsValid():
            raise ValueError(name)
        save_stl(shape, HERE / (name + ".stl"))
        save_step(shape, HERE / (name + ".step"))
    kit = [parts[0]]
    for y in (-27, -9, 9, 27):
        kit.append(move(retainer(), [1, 0, 0, 51, 0, 1, 0, y, 0, 0, 1, 0]))
    save_stl(compound(kit), HERE / "print-kit.stl")
    save_step(placed(compound(parts)), HERE / "spi28-placed.step")
