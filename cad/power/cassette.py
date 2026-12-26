"""Power cassette replacing the holotape deck. Dimensions in assembly mm.
Based on Pip-Boy Unfinished Version by Joshua Driggs, CC BY-NC-SA 4.0.
"""
import math
import trimesh
import housing as h
from housing import M, block, rounded

FLOOR = 56.8
SEAT = 83.8
SKIN = 2.8
BANK_POS = (0, -16.3, FLOOR + .6)
SCREWS = [(-36, -60.5), (50, -60.5), (-36, 6.4), (31, 6.4)]
FRAME = (7.5, -26.75, 100, 72.5)


def native(obj):
    # Self-inverse: world to the original print orientation and back.
    return obj.transform(((-1, 0, 0, 95.848), (0, 0, 1, 0), (0, 1, 0, 0)))


def rect(x0, y0, x1, y1, z0, z1):
    return block((x0+x1)/2, (y0+y1)/2, z0, x1-x0, y1-y0, z1-z0)


def cylinder(x, y, z, r, length):
    return M.cylinder(length, r, circular_segments=64).translate([x, y, z])


def rim(z, height):
    x, y, w, d = FRAME
    return rounded(x, y, z, w, d, height, 6)


def seats(tub, test=False):
    tub -= rect(-39.5, -35.8, 39.5, 3.2, FLOOR, SEAT+6)
    # Separate plug bay with end stops on both sides of the socket.
    tub -= rect(42, -35.8, 54.7, 3.2, FLOOR, SEAT+6)
    tub -= rect(39, -32.4, 43, -.2, FLOOR, SEAT+6)
    # Access to both elbows with the lid off. The lead lies over the Pi.
    tub -= rect(-39.2, -58.2, 54.7, -38, FLOOR if test else 59, SEAT+6)
    tub -= rect(34.5, -41, 54.7, -32, 60, SEAT+6)
    return tub


def coupon():
    # Low, flat mock-up. The tip passes through the stand; no live socket.
    bottom = FLOOR - 2.6
    test = seats(rim(bottom, 16), test=True)
    x, y, z = h.SOCKET
    test += block(x, y, FLOOR-.3, 13, 6, z-FLOOR+.3)
    test -= rounded(x, y, bottom-1, 9.6, 3.6, 8, 1.5)
    for sx, sy in SCREWS:
        test -= cylinder(sx, sy, bottom+9.6, .85, 8)
    return test.translate([0, 0, -bottom])


def build(front=None):
    # A full-height tub behind the Pi. Keep the space above the board open
    # below the high front lip for the insertion stroke of the carrier.
    tub = rounded(7.5, -14.25, FLOOR-2.6, 100, 47.5, SEAT-FLOOR+2.6, 4)
    tub += rim(70.8, SEAT-70.8)
    if front is not None:
        tub += front
        # Close the old eject key slot without altering the display aperture.
        tub += rect(-9.8, -66, 18.6, -61, 72.5, 79.5)
    tub = seats(tub)
    # Relief for the rotating black link on the original back.
    notch = rect(35, 5.8, 63, 15, 60, 77)
    notch = M.batch_hull([notch, rect(35, 10, 63, 15, 80, 81.2)])
    tub -= notch
    for x, y in SCREWS:
        tub -= cylinder(x, y, SEAT-6.4, .85, 8)
    return tub


def cover():
    face = rim(0, SKIN)
    # Raised cassette panel and two guarded vent grilles.
    face += rounded(0, -16.3, SKIN-.2, 74, 33, 1.5, 4)
    for x in (-20, 20):
        for r0, r1 in [(4, 6.4), (8.5, 11)]:
            ring = cylinder(0, 0, -1, r1, 7) - cylinder(0, 0, -2, r0, 9)
            for angle in (0, 60, 120):
                ring -= block(0, 0, -2, 28, 2.4, 10).rotate([0, 0, angle])
            face -= ring.translate([x, -16.3, 0])
        face -= cylinder(x, -16.3, SKIN+.5, 2.3, 2)
    for x in (-4.6, 0, 4.6):
        face -= rounded(x, -16.3, -1, 2.5, 14, 7, 1.1)
    for x in range(-28, 46, 6):
        face -= rounded(x, -46.6, -1, 2.8, 11, 6, 1.35)
    for x, y in SCREWS:
        face -= cylinder(x, y, -1, 1.2, 6)
    return face


def loom():
    # Bounding volumes, not a cable drawing. Tail exits toward +X at Pi,
    # toward -Y at power bank. R12 mm bend, 4 mm outside diameter.
    pi = rect(-36, -57, -13.8, -49.58, 57.8, 73.8)
    end = rect(38.5, -32, 53.5, -9, 62, 78)
    path = [(-15, -53.29, 69.9)]
    for i in range(19):
        a = math.radians(5*i)
        path.append((34+12*math.sin(a), -41.29-12*math.cos(a), 69.9))
    path.append((46, -31, 69.9))
    points = [M.sphere(2, circular_segments=20).translate(p) for p in path]
    segments = [M.batch_hull([a, b]) for a, b in zip(points, points[1:])]
    return pi + end + M.batch_boolean(segments, h.md.OpType.Add)


def trial_plate():
    # 8 mm gaps. The three objects can be sliced independently.
    scene = trimesh.Scene()
    for name, x, y in [("cassette-test", 10, 10), ("cassette-lid", 10, 90.5),
                       ("a1653-gauge", 118, 48)]:
        part = trimesh.load_mesh(h.HERE / (name + ".stl"))
        if name == "a1653-gauge":
            part.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [0, 0, 1]))
        part.apply_translation([x, y, 0] - part.bounds[0])
        part.units = "mm"
        scene.add_geometry(part, node_name=name, geom_name=name)
    scene.export(h.HERE / "cassette-trial.3mf")


if __name__ == "__main__":
    h.export(coupon(), "cassette-test")
    h.export(cover(), "cassette-lid")
    h.export(native(build(native(h.original("Front")))), "front-cassette")
    trial_plate()
