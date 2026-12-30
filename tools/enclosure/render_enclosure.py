"""Render the enclosure to PNG. Usage: python render_enclosure.py [output_dir]"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cadquery as cq
import vtk
from PIL import Image, ImageDraw, ImageFont

import make_enclosure as m


def actor(shape, colour, opacity=1.0, lift=0.0, back=0.0):
    pts, tris = shape.val().tessellate(0.1, 0.2)
    points, cells = vtk.vtkPoints(), vtk.vtkCellArray()
    for p in pts:
        points.InsertNextPoint(p.x, p.y + back, p.z + lift)
    for t in tris:
        cells.InsertNextCell(3, t)
    data = vtk.vtkPolyData()
    data.SetPoints(points)
    data.SetPolys(cells)
    normals = vtk.vtkPolyDataNormals()
    normals.SetInputData(data)
    normals.SetFeatureAngle(30)
    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(normals.GetOutputPort())
    a = vtk.vtkActor()
    a.SetMapper(mapper)
    a.GetProperty().SetColor(*[int(colour[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    a.GetProperty().SetOpacity(opacity)
    a.GetProperty().SetAmbient(0.25)
    a.GetProperty().SetDiffuse(0.75)
    return a


def annotate(path, labels):
    """Write names in the margins, each with a line to its part. labels: [(text, (x, y) in pixels)]"""
    img = Image.open(path).convert("RGB")
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 25)
    except OSError:
        font = ImageFont.load_default(25)
    w, h = img.size
    middle = sorted(x for _, (x, _) in labels)[len(labels) // 2]
    for left in (True, False):
        side = sorted((l for l in labels if (l[1][0] < middle) == left), key=lambda l: l[1][1])
        for i, (text, (x, y)) in enumerate(side):
            ty = h * (i + 0.5) / len(side)
            tw = draw.textlength(text, font=font)
            tx = 20 if left else w - 20 - tw
            edge = tx + tw + 8 if left else tx - 8
            draw.line([(edge, ty), (x, y)], fill="#37474f", width=2)
            draw.ellipse([x - 5, y - 5, x + 5, y + 5], fill="#d32f2f")
            draw.rectangle([tx - 6, ty - 17, tx + tw + 6, ty + 17], fill="white")
            draw.text((tx, ty - 15), text, fill="#111111", font=font)
    img.save(path)


def render(actors, camera, path, zoom=1.25, size=(1400, 1000), labels=(), view=None, sun=None):
    """view: ((x, y, z) at the centre, height shown in mm), to frame a detail instead of the whole model.
    sun: direction the main light comes from. Without it the light is at the camera, which can give two faces the same shade."""
    ren = vtk.vtkRenderer()
    ren.SetBackground(1, 1, 1)
    for a in actors:
        ren.AddActor(a)
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetMultiSamples(0)
    win.SetAlphaBitPlanes(1)
    ren.SetUseDepthPeeling(1)
    ren.SetMaximumNumberOfPeels(20)
    ren.SetUseFXAA(1)
    win.SetSize(*size)
    win.AddRenderer(ren)
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(0, 0, 0)
    cam.SetPosition(*camera)
    cam.SetViewUp(0, 0, 1)
    cam.SetParallelProjection(1)
    ren.ResetCamera()
    cam.Zoom(zoom)
    if view:
        centre, height = view
        cam.SetFocalPoint(*centre)
        cam.SetPosition(*[c + 500 * d for c, d in zip(centre, camera)])
        cam.SetParallelScale(height / 2)
        ren.ResetCameraClippingRange()
    if sun:
        for position, strength in ((sun, 0.85), (camera, 0.25)):
            light = vtk.vtkLight()
            light.SetLightTypeToSceneLight()
            light.SetPositional(False)
            light.SetFocalPoint(0, 0, 0)
            light.SetPosition(*position)
            light.SetIntensity(strength)
            ren.AddLight(light)
    win.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(win)
    writer = vtk.vtkPNGWriter()
    writer.SetFileName(path)
    writer.SetInputConnection(grab.GetOutputPort())
    writer.Write()
    spots = []
    for text, point in labels:
        ren.SetWorldPoint(*point, 1)
        ren.WorldToDisplay()
        x, y, _ = ren.GetDisplayPoint()
        spots.append((text, (x, size[1] - y)))
    if spots:
        annotate(path, spots)


UP = 75      # how much of the Solo is drawn


def solo(tilt=m.FACE_TILT):
    """Lower part of the Solo: the controller, and the plastic mount behind it. Only the underside was measured.
    tilt: how far the front face leans forward at the top, in degrees."""
    left, top = m.left_side(), m.HEIGHT + m.GAP + UP
    mirror = [(m.WIDTH - x, y) for x, y in reversed(left)]
    lean = math.tan(math.radians(tilt)) * (top - m.solo_z(0))
    ahead = [(m.WIDTH - left[0][0], -lean), (left[0][0], -lean)] if tilt else []
    body = m.prism(left[:4] + mirror[1:] + ahead).intersect(m.side_profile(-5, m.WIDTH + 5, [
        (0, m.solo_z(0)), (m.FACE_D, m.solo_z(m.FACE_D)), (m.FACE_D, top), (-lean, top)]))
    mount = m.prism(m.mount_outline()).intersect(m.box(-5, m.WIDTH + 5, m.FACE_D, m.DEPTH, m.solo_z(m.DEPTH), top))
    return body, mount


def brackets():
    """The two aluminum brackets, cut off level with the top of the drawn part of the Solo."""
    z, y, inner = m.solo_z(m.DEPTH), m.DEPTH, m.BRACKET_IN
    out = None
    for s in (-1, 1):
        at = lambda a, b: sorted((m.WIDTH / 2 + s * a, m.WIDTH / 2 + s * b))
        part = m.box(*at(inner, inner + m.BRACKET_W), y, y + m.BRACKET_T, z - m.BRACKET_L, m.HEIGHT + m.GAP + UP).edges("|Y").edges("<Z").fillet(m.BRACKET_R)
        for x, bz in m.bolts():
            part = part.cut(m.rod("y", 4, 10, (x, y - 1, bz)))
        out = part if out is None else out.add(part)
    return out.combine()


LOOKS = {"alarm": "c62828", "alarm wires": "212121", "power light": "ef5350", "meter": "212121",
         "delay capacitor": "6a1b9a", "delay resistor and diode": "6a1b9a", "delay connector 1": "9575cd", "delay connector 2": "9575cd",
         "FLOAT ALARM switch": "e53935", "TEMP ALARM switch": "e53935", "power rocker": "212121", "relay": "1565c0", "relay socket": "546e7a"}
NAMES = {   # inside view: part -> label
    "meter": "Temperature meter", "delay capacitor": "Splash delay: capacitor", "power light": "Power light",
    "delay resistor and diode": "Splash delay: resistor and diode", "delay connector 1": "Splash delay: connectors",
    "FLOAT ALARM switch": "Float alarm switch", "TEMP ALARM switch": "Temperature alarm switch", "alarm": "Alarm (flashing buzzer)",
    "12 VDC cable": "12 VDC cable gland", "FLOAT cable": "Float cable gland", "TEMP cable": "Temperature cable gland", "power rocker": "Power switch",
    "relay": "K1 relay", "relay socket": "Relay socket", "lever connector 1": "+12 V junction",
    "lever connector 2": "Ground junction", "small lever connector 1": "D1 connectors",
}
LIFT = 130   # how far the hood is raised in the inside view


def spot(name, part):
    """Where a label's line ends on a part."""
    b = part.val().BoundingBox()
    x, y, z = (b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2, b.zmax
    return x, y, z + (LIFT if m.in_hood(name) else 0)


SEGMENTS = {"1": "bc", "2": "abged", "5": "afgcd", "F": "afge"}


def digits(y, at, scale=1.0, text="152F"):
    """Lit segments of a display, just in front of the plane at depth y. at: the middle."""
    cx, cz = at
    w, h, t, pitch = (v * scale for v in (7.6, 14.2, 1.6, 12.4))
    lit = None
    for i, ch in enumerate(text):
        x0, z0 = cx + (i - (len(text) - 1) / 2) * pitch - w / 2, cz - h / 2
        mid = h / 2
        spans = {   # segment: left, right, bottom, top
            "a": (t, w - t, h - t, h), "g": (t, w - t, mid - t / 2, mid + t / 2), "d": (t, w - t, 0, t),
            "f": (0, t, mid + 0.4, h - 0.4), "b": (w - t, w, mid + 0.4, h - 0.4),
            "e": (0, t, 0.4, mid - 0.4), "c": (w - t, w, 0.4, mid - 0.4),
        }
        for s in SEGMENTS[ch]:
            a, b, c, d = spans[s]
            bar = m.box(x0 + a, x0 + b, y - 0.4, y, z0 + c, z0 + d)
            lit = bar if lit is None else lit.add(bar)
    return lit.combine()


def outside_parts():
    """What shows on the outside of the back and the rear corners: actors."""
    metal, black = "b0bec5", "212121"
    parts = []

    (u, z), place = m.POWER_AT, m.corner_frame()
    parts.append(actor(place(m.box(u - 7.5, u + 7.5, -2, 0, z - 10.5, z + 10.5)), black))
    parts.append(actor(place(m.box(u - 5, u + 5, -4, 0, z - 8, z + 8)), "455a64"))
    for name, (x, z, _) in m.REAR_HOLES.items():
        y = m.FACE_D
        length = 115 if m.ALTERNATE and name == "12 VDC" else 75     # staggered, so that the three connectors don't crowd
        gland = m.rod("y", 15, 6, (x, y, z)).union(m.rod("y", 12.5, 14, (x, y, z)))
        r = 10          # of the bend
        bend = (cq.Workplane("XZ", origin=(x, y + 12, z)).circle(2.5).revolve(90, (-20, -r, 0), (20, -r, 0)))
        cable = m.rod("y", 5, 13, (x, y, z)).union(bend.union(m.rod("z", 5, length, (x, y + 12 + r, z - r - length))))
        plug = m.rod("z", 14, 30, (x, y + 12 + r, z - r - length - 30))
        parts += [actor(gland, "37474f"), actor(cable, black), actor(plug, metal)]
    for x, z in m.bolts():
        parts.append(actor(m.rod("y", m.BOLT_HEAD, 0.9, (x, m.DEPTH - m.BACK - 0.9, z)).union(
            m.rod("y", 7.2, m.BOLT_HEAD_H, (x, m.DEPTH - m.BACK - m.BOLT_HEAD_H, z))), "f9a825"))
    return parts


def meter_face(lift=0.0):
    """The meter's bezel and lit digits: actors. Its digits are 7 mm tall."""
    (w, h), z = m.METER_BEZEL, m.FRONT_Z
    return [actor(m.box(m.METER_X - w / 2, m.METER_X + w / 2, -4, 0, z - h / 2, z + h / 2), "212121", lift=lift),
            actor(digits(-4, (m.METER_X, z + 2), 0.5), "ff1744", lift=lift)]


def front_parts():
    """What shows on the front panel: actors."""
    parts = [actor(m.rod("y", m.ALARM_FRONT, 9, (m.ALARM_X, -9, m.FRONT_Z)), "c62828")]
    for _, _, x, z in m.front_switches():
        parts += [actor(m.rod("y", m.SWITCH_NUT, 3, (x, -3, z)), "b0bec5"), actor(m.rod("y", 6, 18, (x, -20, z)), "e53935")]
    if m.ALTERNATE:
        return parts + meter_face()
    return parts + [actor(m.rod("y", m.LED_FRONT, 2, (m.LED_X, -2, m.FRONT_Z)), "b0bec5"), actor(m.rod("y", 7, 5, (m.LED_X, -5, m.FRONT_Z)), "ff1744")]


def pictures(alternate, out):
    m.configure(alternate)
    box = "alternate" if alternate else "primary"
    os.makedirs(os.path.join(out, box), exist_ok=True)
    prefix = os.path.join(out, box, box)
    hood, tray, parts = m.hood(), m.tray(), m.envelopes()

    front = [actor(hood, "cfd8dc"), actor(tray, "78909c"), actor(solo()[0], "3a3f44"), actor(solo()[1], "26292c"),
             actor(brackets(), "b8c4cc")] + front_parts() + outside_parts()
    render(front, (-0.55, -1, 0.22), prefix + "-front.png", sun=(0.35, -1, 0.6))
    render(front, (-1, 0, 0), prefix + "-side.png")

    shown = [n for n in parts if not n.startswith("bracket") and not n.endswith("outside")]
    render([actor(hood, "90a4ae", 0.22, LIFT), actor(tray, "78909c")]
           + (meter_face(LIFT) if alternate else [])
           + [actor(parts[n], LOOKS.get(n, "b0bec5"), lift=LIFT if m.in_hood(n) else 0) for n in shown],
           (-0.45, -1, 1.0), prefix + "-inside.png", zoom=0.95, size=(1700, 1300),
           labels=[(NAMES[n], spot(n, parts[n])) for n in shown if n in NAMES])

    y = m.FACE_D + 22
    labels = [("12 VDC cable, with its connector at the end", (m.REAR_HOLES["12 VDC"][0], y, -70)),
              ("Float cable, with its connector at the end", (m.REAR_HOLES["FLOAT"][0], y, -70)),
              ("Power switch", m.on_corner(m.POWER_AT[0], -4, m.POWER_AT[1])),
              ("Tray screws (6)", m.tilted(*m.corners()[3], 0)), ("Drain hole", m.tilted(*m.DRAIN, 0)),
              ("Bracket (2)", (m.WIDTH / 2 + 80, m.DEPTH + m.BRACKET_T, 70)),
              ("Flange in front of the bracket (2)", (m.WIDTH / 2 + 80, m.DEPTH - 2, m.bottom_z(m.DEPTH))),
              ("Leg (2)", (m.WIDTH - 36, m.DEPTH - 15, m.bottom_z(m.DEPTH))),
              ("Opening for your hand", (m.WIDTH / 2 + 10, m.FACE_D, 12))]
    if alternate:
        labels.append(("Temperature cable, with its connector", (m.REAR_HOLES["TEMP"][0], y, -70)))
    scene = [actor(hood, "cfd8dc"), actor(tray, "78909c"), actor(brackets(), "b8c4cc"), actor(solo()[0], "3a3f44"),
             actor(solo()[1], "26292c")] + outside_parts()
    render(scene, (-0.42, 1, -0.62), prefix + "-below.png", zoom=1.15, size=(1700, 1300), labels=labels, sun=(-0.9, 0.7, -0.6))


HOOD, TRAY, SCREW, INSERT = "cfd8dc", "78909c", "f9a825", "b8860b"


def screw(x, y, drop=0.0):
    """M3 x 10 tray screw, its head against the underside of the floor."""
    return m.tilt(m.rod("z", 5.5, 2, (x, y, -2 - drop)).union(m.rod("z", 3, 10, (x, y, -drop))))


def insert(x, y, drop=0.0):
    """M3 heat-set insert, flush with the underside of its boss."""
    z = m.FLOOR + m.FIT - drop
    return m.tilt(m.rod("z", m.INSERT_D, 5, (x, y, z)).cut(m.rod("z", 3, 7, (x, y, z - 1))))


def stack(paths, out):
    """Join pictures one above the other and delete the originals."""
    images = [Image.open(p).convert("RGB") for p in paths]
    sheet = Image.new("RGB", (max(i.width for i in images), sum(i.height for i in images)), "white")
    y = 0
    for i in images:
        sheet.paste(i, (0, y))
        y += i.height
    sheet.save(out)
    for p in paths:
        os.remove(p)


def structure_pictures(alternate, out):
    """The printed parts alone: the inside of each half, and how the halves join."""
    m.configure(alternate)
    box = "alternate" if alternate else "primary"
    prefix = os.path.join(out, box, box)
    hood, tray = m.hood(), m.tray()
    corners, size = m.corners(), (1700, 780)
    bx, bz = m.bolts()[2]
    labels = [("Top, 4 mm", (100, 60, m.top_z(60) - m.TOP)), ("Front, 3 mm", (62, m.WALL, 12)), ("Back, 3 mm", (110, m.FACE_D - m.WALL, 0)),
              ("Ledge above the floor (2)", m.tilted(100, m.WALL + 1.5, m.FLOOR + m.FIT)),
              ("Leg, hollow (2)", (m.WIDTH - 36, m.DEPTH - 15, m.bottom_z(m.DEPTH))), ("Slot for a bracket screw (4)", (bx, m.DEPTH - m.BACK, bz)),
              ("Flange, 5 mm (2)", (m.WIDTH + 5, m.DEPTH - m.BACK, -8)),
              ("12 VDC cable hole", (m.REAR_HOLES["12 VDC"][0], m.FACE_D - m.WALL, m.REAR_HOLES["12 VDC"][1])),
              ("Float cable hole", (m.REAR_HOLES["FLOAT"][0], m.FACE_D - m.WALL, m.REAR_HOLES["FLOAT"][1])),
              ("Power switch opening", m.on_corner(m.POWER_AT[0], m.ROCKER_PANEL, m.POWER_AT[1])),
              ("Screw boss (6)", m.tilted(*corners[0], m.FLOOR + m.FIT))]
    labels += [(f"{NAMES[name]} hole", (x, m.WALL, z)) for name, _, x, z in m.front_switches()] + [("Alarm hole", (m.ALARM_X, m.WALL, m.FRONT_Z))]
    if alternate:
        labels += [("Meter cutout", (m.METER_X, m.WALL, m.FRONT_Z)),
                   ("Temperature cable hole", (m.REAR_HOLES["TEMP"][0], m.FACE_D - m.WALL, m.REAR_HOLES["TEMP"][1]))]
    else:
        labels.append(("Power light hole", (m.LED_X, m.WALL, m.FRONT_Z)))
    front_half = [l for l in labels if "switch hole" in l[0] or l[0] in ("Alarm hole", "Meter cutout", "Power light hole", "Front, 3 mm")]
    rear_half = [l for l in labels if l not in front_half]
    render([actor(hood, HOOD)], (0, -0.8, -0.8), prefix + "-s1.png", zoom=1.3, size=size, labels=rear_half)
    render([actor(hood, HOOD)], (0.3, 0.75, -0.9), prefix + "-s3.png", zoom=1.25, size=size, labels=front_half)

    labels = [("Floor, 4 mm", m.tilted(20, 48, m.FLOOR)), ("Tray screw hole (6)", m.tilted(*corners[0], m.FLOOR)),
              ("Drain hole", m.tilted(*m.DRAIN, m.FLOOR)),
              ("Upright for the relay socket, 2.6 mm", m.tilted(149, m.SOCKET_BACK + 0.3, 25)),
              ("Relay socket screw hole (2)", m.tilted(m.SOCKET_X + m.SOCKET_HOLES[1][0], m.SOCKET_BACK + 0.3, m.SOCKET_Z + m.SOCKET_H / 2 + 7.5)),
              ("Stiffening ribs, 3 mm", m.tilted(134, 11, 8)),
              ("Brace for the upright", m.tilted(m.SIDE_WEB[0], m.SOCKET_BACK - 9, 14)),
              ("Cup for the capacitor", m.tilted(m.CAP_X, m.CAP_Y - 11, 12)) if alternate else
              ("Cradle for the capacitor", m.tilted(m.CRADLE_X - 9.5, m.CRADLE_Y - 8, 12))]
    render([actor(tray, TRAY)], (-0.45, -0.8, 0.89), prefix + "-s2.png", zoom=1.2, size=size, labels=labels)
    stack([prefix + "-s1.png", prefix + "-s3.png", prefix + "-s2.png"], prefix + "-structure.png")

    # The halves apart, with each screw below the hole it goes through
    apart, drop = 62, 22
    # The hood is raised straight up, the way the tray goes in. The screws then go in square to the floor.
    paths = [actor(m.rod("z", 0.5, apart, m.tilted(*c, m.FLOOR)), "d32f2f") for c in corners]
    paths += [actor(m.tilt(m.rod("z", 0.5, drop + m.FLOOR, (*c, -drop))), "d32f2f") for c in corners]
    render([actor(hood, "90a4ae", 0.3, apart), actor(tray, TRAY)] + paths
           + [actor(insert(*c), INSERT, lift=apart) for c in corners] + [actor(screw(*c, drop), SCREW) for c in corners],
           (-0.45, -0.88, 0.6), prefix + "-assembly.png", zoom=0.95, size=(1700, 1050),
           labels=[("Hood: stays on the brackets", (40, 0, apart + 45)), ("Tray: lifts in from below", m.tilted(m.WALL + m.FIT, 46, 2)),
                   ("M3 heat-set insert in each boss (6)", tuple(a + b for a, b in zip(m.tilted(*corners[1], 7), (0, 0, apart)))), ("Screw hole in the floor (6)", m.tilted(*corners[3], m.FLOOR)),
                   ("M3 x 10 screw from below (6)", m.tilted(*corners[3], -drop - 1))])


def joint_picture(out):
    """Slices through a tray screw and through the bracket screws. Drawn for the primary box."""
    m.configure(False)
    hood, tray, (body, mount), bars = m.hood(), m.tray(), solo(), brackets()

    def slices(x, parts):
        keep, face = m.box(-15, x, -5, 150, -60, 150), m.box(x, x + 0.05, -5, 150, -60, 150)
        return ([actor(p.intersect(keep), pale) for p, pale, _ in parts if pale]
                + [actor(p.intersect(face), dark) for p, _, dark in parts])

    p = [os.path.join(out, f"joint-{i}.png") for i in range(2)]
    x, z = m.bolts()[1]
    foot = m.bottom_z(m.DEPTH)
    screws = None
    inside = m.DEPTH - m.BACK
    for bx, bz in m.bolts()[:2]:       # flanged button head inside, threaded into the bracket
        one = m.rod("y", 4, m.BOLT_L, (bx, inside, bz)).union(m.rod("y", m.BOLT_HEAD, 0.9, (bx, inside - 0.9, bz)))
        one = one.union(m.rod("y", 7.2, m.BOLT_HEAD_H, (bx, inside - m.BOLT_HEAD_H, bz)))
        screws = one if screws is None else screws.add(one)
    screws = screws.combine()
    bars = bars.cut(screws)
    # The mounting plate reaches about 0.8" below the plastic mount (from a photo)
    y = m.DEPTH + m.BRACKET_T
    plate = m.box(-12, m.WIDTH + 12, y, y + 0.125 * m.IN, m.solo_z(m.DEPTH) - 0.8 * m.IN, 150)
    render(slices(x, [(hood, "eceff1", "64b5f6"), (tray, "cfd8dc", "546e7a"), (body, None, "3a3f44"), (mount, None, "26292c"),
                      (bars, None, "90a4ae"), (plate, None, "455a64"), (screws, None, SCREW)]),
           (1, 0, 0), p[0], size=(1700, 900), view=((x, m.DEPTH - 2, 10), 70),
           labels=[("Aluminum bracket", (x, m.DEPTH + 1.6, 40)), ("Flange of the hood, 5 mm", (x, m.DEPTH - 2.5, foot + 4)),
                   ("Mounting plate", (x, m.DEPTH + 4.8, 30)), ("M4 x 8 screw (4), from the front", (x, m.DEPTH - m.BACK - 1, z))])
    x, y = m.corners()[1]
    c = m.tilted(x, y, 4)
    render(slices(x, [(hood, "eceff1", "64b5f6"), (tray, "cfd8dc", "546e7a"), (insert(x, y), None, INSERT), (screw(x, y), None, SCREW)]),
           (1, 0, 0), p[1], size=(1700, 800), view=(c, 22),
           labels=[("Hood boss", m.tilted(x, y + 3, 9)), ("M3 heat-set insert", m.tilted(x, y + 1.75, 6)),
                   ("0.3 mm gap", m.tilted(x, y - 3.5, m.FLOOR + 0.15)), ("Tray floor, 4 mm", m.tilted(x, y + 7, 2)),
                   ("M3 x 10 screw", m.tilted(x, y, -1))])
    stack(p, os.path.join(out, "joint.png"))


def gauge_picture(out):
    """The three gauges on their own, and held against the Solo."""
    z, gold = m.solo_z(0), "f9a825"
    outline, mount, angle = m.outline_gauge(), m.mount_gauge(), m.angle_gauge()
    against = [outline.translate((0, 0, -1.6)).rotate((0, 0, 0), (1, 0, 0), -m.ANGLE).translate((0, 0, z)),
               mount.translate((0, m.FACE_D, m.solo_z(m.DEPTH) - 1.6)),
               angle.rotate((0, 0, 0), (0, 0, 1), m.FACE_TILT).rotate((0, 0, 0), (1, 1, 1), 120).translate((m.WIDTH / 2 - 2, 0, z))]
    text = [("outline-gauge", "Flat frame, 200 × 93.7 mm, 1.6 mm thick", "Seen from below. The shorter angled edges go at the front."),
            ("mount-gauge", "Flat frame, 168.4 × 40.4 mm, 1.6 mm thick", "Seen from below. The wider edge goes at the back."),
            ("angle-gauge", "Bent strip, 4 mm thick, opens 18.5° past square", "It should touch the front and underside, with no gap.")]
    solids = [actor(shape, colour) for shape, colour in zip(solo(), ("5a6168", "33383c"))]
    gauge_sheet(os.path.join(out, "gauges.png"), [
        (part, 215 if i < 2 else 145, True, words, "Held against the Solo", solids + [actor(placed, gold)],
         (-1, -0.55, -0.12) if i == 2 else (-0.5, -0.75, -0.85))
        for i, (part, placed, words) in enumerate(zip((outline, mount, angle), against, text))])


def box_gauge_picture(alternate, out):
    """One box's own gauges, and where each is used."""
    m.configure(alternate)
    box = "alternate" if alternate else "primary"
    gold, (body, back) = "f9a825", solo()
    dark = [actor(body, "5a6168"), actor(back, "33383c")]
    fitted = front_parts()
    side = m.side_gauge().rotate((0, 0, 0), (1, 1, 1), 120).translate((m.WIDTH / 2, 0, 0))
    hood = m.hood()
    front, rear = m.front_piece(hood), m.rear_pieces(hood)
    rest = hood.cut(rear[0]).cut(rear[1]).intersect(m.box(-5, m.WIDTH + 5, -5, m.FACE_D, -60, 150))      # without its legs
    size = lambda part: "Flat {}, {:.0f} × {:.0f} mm, 3 mm thick".format("frame" if part is flat else "plate", *(getattr(part.val().BoundingBox(), a) for a in ("xlen", "ylen")))
    flat, (plate, joined) = m.side_gauge(), (m.front_gauge(hood), m.rear_gauge(hood))
    tries = ("Try the real switches, alarm and meter in it.", "Try the cable glands and power switch in it.") if alternate else (
        "Try the real power light, switch and alarm in it.", "Try the cable glands and power switch in it.")
    gauge_sheet(os.path.join(out, box, box + "-gauges.png"), [
        (plate, 215, False, (box + "-front-gauge", size(plate), tries[0]),
         "Held under the Solo, with the parts fitted", dark + [actor(front, gold)] + fitted, (-0.55, -1, 0.1)),
        (flat, 215, False, (box + "-side-gauge", size(flat), "It shows how low the box will hang."),
         "Held against the Solo", dark + [actor(side, gold)], (-1, -0.75, -0.25)),
        (joined, 120, False, (box + "-rear-gauge", size(joined), tries[1]),
         "Where its two halves are on the box (legs left out)", [actor(rest, "cfd8dc")] + [actor(p, gold) for p in rear], (-0.6, 1, 0.15))])


def gauge_sheet(path, items):
    """Three gauges side by side. Each item: gauge, width shown (mm), seen from straight above, (name, size, note), heading, scene, camera."""
    font = lambda s, bold=False: ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", s)
    sheet = Image.new("RGB", (2700, 1520), "white")
    draw = ImageDraw.Draw(sheet)
    part_png = path + ".part.png"
    for i, (part, across, above, words, heading, scene, camera) in enumerate(items):
        for y, s, f, c in ((25, words[0], font(38, True), "#111111"), (75, words[1], font(26), "#555555"),
                           (745, heading, font(30, True), "#111111"), (785, words[2], font(26), "#555555")):
            draw.text((900 * i + 40, y), s, fill=c, font=f)
        b = part.val().BoundingBox()
        middle = ((b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2, 0)
        if above:       # that view comes out turned a quarter turn
            render([actor(part, "f9a825")], (0, -0.001, 1), part_png, size=(580, 860), view=(middle, across))
            sheet.paste(Image.open(part_png).convert("RGB").rotate(90, expand=True), (900 * i + 20, 125))
        else:
            render([actor(part, "f9a825")], (0, -0.45, 1), part_png, size=(860, 580), view=(middle, across * 580 / 860))
            sheet.paste(Image.open(part_png).convert("RGB"), (900 * i + 20, 125))
        render(scene, camera, part_png, size=(860, 640))
        sheet.paste(Image.open(part_png).convert("RGB"), (900 * i + 20, 850))
    for x in (900, 1800):
        draw.line([(x, 30), (x, 1490)], fill="#cfd8dc", width=2)
    sheet.save(path)
    os.remove(part_png)


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "HW", "enclosure")
    with ProcessPoolExecutor(max_workers=5) as pool:
        for job in ([pool.submit(f, alternate, folder) for f in (pictures, structure_pictures, box_gauge_picture) for alternate in (False, True)]
                    + [pool.submit(joint_picture, folder), pool.submit(gauge_picture, folder)]):
            job.result()
