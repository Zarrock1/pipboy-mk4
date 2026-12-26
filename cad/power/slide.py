"""Sliding cassette, passive vents and dual push encoders, in assembly mm.
Original shell: Joshua Driggs (ZapWizard), CC BY-NC-SA 4.0.
"""
import math

import trimesh
import housing as h
import cassette as c
from cassette import rect, cylinder
from housing import rounded, block

Z = c.SEAT
RELEASE = 2.1
ENCODERS = [(66.5, 23.5), (83, 2.5)]  # X, Z in the original STEP
PANEL = -71.8
WALL = 2.6
VENTS = [-12.5, -3, 5, 13, 22]


def rails():
    # 45 degree undersides reduce the unsupported lip to 0.4 mm.
    def track(y, sign):
        outer = rect(-40.4, -2.1, 53.5, 0, Z-.6, Z+4.4)
        top = rect(-40.4, -.1, 53.5, 2, Z+3.7, Z+4.4)
        slant = h.M.batch_hull([rect(-40.4, -.1, 53.5, 0, Z+2.1, Z+3.7),
                               rect(-40.4, -.1, 53.5, 1.6, Z+3.7, Z+4)])
        part = outer + top + slant
        return (part if sign == 1 else part.mirror((0, 1, 0))).translate([0, y, 0])

    guides = track(-60.8, 1)
    guides -= rect(38.5, -65, 49, -57, Z-1, Z+6)
    guides += track(7.3, -1)
    guides += rect(-42.4, -57.8, -40.2, 4.3, Z-.6, Z+4.2)
    return guides


def lid():
    part = c.cover()
    for x, y in c.SCREWS:
        part += cylinder(x, y, 0, 1.5, c.SKIN)
    part = part ^ rect(-39.8, -60.4, 55.5, 6.9, -1, 7)
    part -= rect(-43, -62, 58, -58.1, 2, 6)
    part -= rect(-43, 4.6, 58, 9, 2, 6)
    # A flat leaf bends in the layer plane. Round the slot at the root.
    part -= rect(11, -58.1, 57, -54.6, -1, 7)
    part -= cylinder(11, -56.35, -1, 1.75, 8)
    part -= rect(48.5, -62, 58, -54.6, -1, 7)
    # Vertical stop at the right. The slope on the left leads into the rail.
    hook = h.md.CrossSection([[(39,-60.3), (43,-62.4), (48.5,-62.4),
                               (48.5,-59.4), (39,-59.4)]]).extrude(2)
    part += hook
    for x in (43, 46.5, 50):
        part += rounded(x, -21, 2.6, 2.1, 20, 1.5, 1)
    return part


def add_tracks(case):
    for x, y in c.SCREWS:
        case += cylinder(x, y, Z-6.6, 1.1, 6.6)
    return case + rails()


def test_frame():
    # Same profile and release notch, without the bulk of the battery well.
    frame = c.rim(Z-3, 3) - rect(-38, -58.2, 53, 4.7, Z-4, Z+1)
    return (frame + rails()).translate([0, 0, 3-Z])


def face(x, y, z, part):
    # Positive local Z points out of the control panel, towards the viewer.
    return part.rotate((90, 0, 0)).translate((x, y, z))


def controls(case):
    # Remove the former dial recess and close the old gear apertures.
    pads = [rounded(x, z, 54, 23, 23, -PANEL-54, 5) for x, z in ENCODERS]
    panel = h.M.batch_hull(pads)
    panel += rounded(73.5, 2, 54, 27, 23, -PANEL-54, 4)
    case += face(0, 0, 0, panel)
    for x, z in ENCODERS:
        cut = rounded(0, 0, -31, 19, 19, 31-WALL, 1.3)
        cut += cylinder(0, 0, -4, 3.8, 8)
        case -= face(x, PANEL, z, cut)
    for x in VENTS:
        case -= face(x, -56, -23.5, rounded(0, 0, 0, 3, 9, 22, 1.45))
    return case


def d_shaft(extra, z, height):
    # 6 mm shaft and 4.5 across the flat. Extra is radial allowance.
    shaft = cylinder(0, 0, z, 3+extra, height)
    return shaft - rect(1.5+extra, -5, 6, 5, z-1, z+height+1)


def knob(extra=.10):
    # Face down during printing. A relief behind the D pocket clears the
    # cylindrical portion of the shaft. The face also forms the axial stop.
    part = cylinder(0, 0, 0, 9.5, 12)
    for i in range(24):
        a = math.radians(15*i)
        part -= cylinder(9.85*math.cos(a), 9.85*math.sin(a), -1, 1.05, 14)
    part -= d_shaft(extra, 2, 12)
    part -= cylinder(0, 0, 8, 3.45, 5)
    part -= cylinder(0, 5.8, -1, 1.25, 1.6)
    return part


def fit_strip():
    piece = rounded(0, 0, 0, 53, 14, WALL, 2)
    piece -= cylinder(-19, 0, -1, 3.8, 5)
    for x, e in zip((-6, 7, 20), (0, .1, .2)):
        piece -= d_shaft(e, -1, 5)
    return piece


def kit():
    scene = trimesh.Scene()
    for name, x, y in [("rail-test", 10, 10), ("slide-lid", 10, 91),
                       ("encoder-fit", 10, 167), ("dial", 71, 166), ("dial", 97, 166)]:
        obj = trimesh.load_mesh(h.HERE / (name + ".stl"))
        obj.apply_translation([x, y, 0] - obj.bounds[0])
        obj.units = "mm"
        scene.add_geometry(obj, geom_name=name, node_name=name + str(x))
    scene.export(h.HERE / "slide-trial.3mf")


def front():
    shell = c.build(c.native(h.original("Front")))
    return c.native(controls(add_tracks(shell)))


if __name__ == "__main__":
    h.export(test_frame(), "rail-test")
    h.export(lid(), "slide-lid")
    h.export(fit_strip(), "encoder-fit")
    h.export(knob(), "dial")
    h.export(knob(0), "dial-60")
    h.export(knob(.2), "dial-64")
    kit()
    h.export(front(), "front-slide")
