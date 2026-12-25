"""Render the enclosure to PNG. Usage: python render_enclosure.py [output_dir]"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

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


def render(actors, camera, path, zoom=1.25, size=(1400, 1000), labels=(), view=None):
    """view: ((x, y, z) at the centre, height shown in mm), to frame a detail instead of the whole model."""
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


def solo():
    """Rough stand-in for the lower part of the Solo panel. Its shape above the underside is a guess."""
    d = m.DEPTH
    return m.side_profile(0, m.WIDTH, [(0, m.HEIGHT), (d, m.top_z(d)), (d, m.HEIGHT + 75), (0, m.HEIGHT + 75)])


hood, tray, parts = m.hood(), m.tray(), m.envelopes()
LOOKS = {"alarm": "c62828", "power switch": "e53935", "ARM switch": "e53935", "display": "111111", "board": "2e7d32",
         "Nano": "1565c0", "RTD amplifier": "1565c0", "relay": "1565c0", "relay socket": "546e7a"}
NAMES = {   # inside view: part -> label
    "power switch": "Power switch", "ARM switch": "ARM switch", "alarm": "Alarm (flashing buzzer)",
    "display": "Temperature display", "12 VDC connector": "12 VDC jack", "FLOAT connector": "Float connector",
    "RTD connector": "Temperature probe connector", "UNITS button": "Units button", "USB (floor)": "USB port",
    "RESET (floor)": "Reset button", "board": "Controller PCB", "Nano": "Arduino Nano",
    "RTD amplifier": "MAX31865 amplifier", "terminals": "Screw terminals", "board buzzer": "Board buzzer",
    "relay": "K1 relay", "relay socket": "Relay socket", "lever connector 1": "+12 V junction",
    "lever connector 2": "Ground junction", "small lever connector 1": "D1 connectors",
}
LIFT = 125   # how far the hood is raised in the inside view


def spot(name, part):
    """Where a label's line ends on a part."""
    b = part.val().BoundingBox()
    x, y, z = (b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2, b.zmax
    if name == "board":
        x, y, z = m.tilted(b.xmin + 6, m.BOARD_Y + 3, m.WALL + m.STANDOFF + 1.6)
    if name == "terminals":
        x = b.xmax - 12
    return x, y, z + (LIFT if m.in_hood(name) else 0)


SEGMENTS = {"1": "bc", "2": "abged", "5": "afgcd", "F": "afge"}


def digits(y, text="152F"):
    """Lit segments of the 0.56" display, just in front of the plane at depth y."""
    w, h, t, pitch = 7.6, 14.2, 1.6, 12.4
    lit = None
    for i, ch in enumerate(text):
        x0, z0 = m.DISPLAY_X + (i - (len(text) - 1) / 2) * pitch - w / 2, m.FRONT_Z - h / 2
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


def pictures(relay, out):
    m.configure(relay)
    box = "relay" if relay else "arduino"
    os.makedirs(os.path.join(out, box), exist_ok=True)
    prefix = os.path.join(out, box, box)
    hood, tray, parts = m.hood(not relay, not relay), m.tray(relay), m.envelopes(relay)

    front = [actor(hood, "cfd8dc"), actor(tray, "78909c"), actor(solo(), "3a3f44"),
             actor(m.rod("y", m.ALARM_FRONT, 9, (m.ALARM_X, -9, m.FRONT_Z)), "c62828")]
    if not relay:
        front.append(actor(m.box(m.DISPLAY_X - 25, m.DISPLAY_X + 25, 1, 3, m.FRONT_Z - 9, m.FRONT_Z + 9), "111111"))
        front.append(actor(digits(1), "ffffff"))
    for x, c in ((m.POWER_X, "e53935"), (m.ARM_X, "e53935")):
        front.append(actor(m.rod("y", 14, 3, (x, -3, m.FRONT_Z)), "b0bec5"))
        front.append(actor(m.rod("y", 6, 18, (x, -20, m.FRONT_Z)), c))
    render(front, (-0.55, -1, 0.22), prefix + "-front.png")
    render(front, (-1, 0, 0), prefix + "-side.png")

    shown = [n for n in parts if not n.startswith("bolt")]
    render([actor(hood, "90a4ae", 0.22, LIFT), actor(tray, "78909c")]
           + ([] if relay else [actor(digits(m.WALL), "ffffff", lift=LIFT)])
           + [actor(parts[n], LOOKS.get(n, "b0bec5"), lift=LIFT if m.in_hood(n) else 0) for n in shown],
           (-0.45, -1, 1.0), prefix + "-inside.png", zoom=0.95, size=(1700, 1300),
           labels=[(NAMES[n], spot(n, parts[n])) for n in shown if n in NAMES])

    under = {"12 VDC jack": m.CONNECTORS["12 VDC"], "Float connector": m.CONNECTORS["FLOAT"]}
    if not relay:
        under.update({"Temperature probe connector": m.CONNECTORS["RTD"], "USB port": m.FLOOR_HOLES["USB"],
                      "Reset button": m.FLOOR_HOLES["RESET"]})
    render([actor(hood, "cfd8dc"), actor(tray, "78909c")], (-0.8, 1, -0.7), prefix + "-below.png",
           zoom=0.85, labels=[(t, m.tilted(h[0], h[1], 0)) for t, h in under.items()]
           + [("Tray screws (4)", m.tilted(*m.corners()[2], 0)), ("Drain hole", m.tilted(m.WIDTH / 2, m.back_y(m.WALL) - 3, 0))])


HOOD, TRAY, SCREW, INSERT = "cfd8dc", "78909c", "f9a825", "b8860b"


def screw(x, y, drop=0.0):
    """M3 x 8 tray screw, its head against the underside of the floor."""
    return m.tilt(m.rod("z", 5.5, 2, (x, y, -2 - drop)).union(m.rod("z", 3, 8, (x, y, -drop))))


def insert(x, y, drop=0.0):
    """M3 heat-set insert, flush with the underside of its boss."""
    z = m.WALL + m.FIT - drop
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


def structure_pictures(relay, out):
    """The printed parts alone: the inside of each half, and how the halves join."""
    m.configure(relay)
    box = "relay" if relay else "arduino"
    prefix = os.path.join(out, box, box)
    hood, tray = m.hood(not relay, not relay), m.tray(relay)
    corners, size = m.corners(), (1700, 780)
    under = lambda y: m.top_z(y) - m.TOP / math.cos(math.radians(m.ANGLE))   # inside of the sloped top

    bolt = m.BOLTS[1]
    labels = [("Sloped top, 4 mm", (100, 70, under(70))), ("Front, 3 mm", (62, m.WALL, 10)),
              ("Side, 3 mm", (m.WIDTH - m.WALL, 70, 0)), ("Lip that stops the tray's back", (100, 95, under(95) - 3)), ("Bolt hole to the Solo (2)", (*bolt, under(bolt[1]))),
              ("Front screw boss (2)", m.tilted(*corners[0], m.WALL)), ("Rear screw boss (2)", m.tilted(*corners[3], m.WALL))]
    if not relay:
        labels.append(("Display clamp post (4)", (m.DISPLAY_X - m.CLAMP_X, m.POST_END, m.FRONT_Z + m.CLAMP_Z)))
    render([actor(hood, HOOD)], (-0.35, 0.47, -1.16), prefix + "-s1.png", zoom=1.2, size=size, labels=labels)

    labels = [("Floor, 3 mm", m.tilted(30, 30, m.WALL)), ("Back, 3 mm", m.tilted(30, m.back_y(30), 30)),
              ("Tray screw hole (4)", m.tilted(*corners[0], m.WALL)),
              ("Gusset (2)", m.tilted(62, m.back_y(9) - 4, 9)),
              ("Connector holes", m.tilted(*m.CONNECTORS["12 VDC"][:2], m.WALL))]
    if relay:
        labels += [("Upright for the relay socket, 2.6 mm", m.tilted(125, m.SOCKET_BACK + 0.3, 25)),
                   ("Relay socket screw hole (2)", m.tilted(m.SOCKET_X + m.SOCKET_HOLES[1][0], m.SOCKET_BACK + 0.3, m.SOCKET_Z + m.SOCKET_H / 2 + 7.5)),
                   ("Stiffening ribs, 3 mm", m.tilted(110, 11, 7)),
                   ("Web to the back (4)", m.tilted(m.WEBS[0], 90, m.WEB_TOP))]
    else:
        labels += [("Standoff for the PCB (4)", m.tilted(*m.on_board(*m.BOARD_HOLES[0]), m.WALL + m.STANDOFF)),
                   ("USB port hole", m.tilted(*m.FLOOR_HOLES["USB"][:2], m.WALL))]
    render([actor(tray, TRAY)], (-0.45, -0.8, 0.89), prefix + "-s2.png", zoom=1.2, size=size, labels=labels)
    stack([prefix + "-s1.png", prefix + "-s2.png"], prefix + "-structure.png")

    # The halves apart, with each screw below the hole it goes through
    apart, drop = 62, 22
    # The hood is raised straight up, the way the tray goes in. The screws then go in square to the floor.
    paths = [actor(m.rod("z", 0.5, apart, m.tilted(*c, m.WALL)), "d32f2f") for c in corners]
    paths += [actor(m.tilt(m.rod("z", 0.5, drop + m.WALL, (*c, -drop))), "d32f2f") for c in corners]
    render([actor(hood, "90a4ae", 0.3, apart), actor(tray, TRAY)] + paths
           + [actor(insert(*c), INSERT, lift=apart) for c in corners] + [actor(screw(*c, drop), SCREW) for c in corners],
           (-0.45, -0.88, 0.6), prefix + "-assembly.png", zoom=0.95, size=(1700, 1050),
           labels=[("Hood: stays bolted to the Solo", (20, 0, apart + 45)), ("Tray: lifts in from below", m.tilted(m.WALL + m.FIT, 50, 1.5)),
                   ("M3 heat-set insert in each boss (4)", tuple(a + b for a, b in zip(m.tilted(*corners[1], 6), (0, 0, apart)))), ("Screw hole in the floor (4)", m.tilted(*corners[2], m.WALL)),
                   ("M3 x 8 screw from below (4)", m.tilted(*corners[2], -drop - 1))])


def joint_picture(out):
    """Slice through the two left screws. The joint is the same on both boxes."""
    m.configure(True)
    x, front = m.corners()[0]
    rear = m.corners()[1][1]
    keep, face = m.box(-5, x, -5, 110, -40, 60), m.box(x, x + 0.05, -5, 110, -40, 60)
    hood, tray = m.hood(False, False), m.tray(True)
    # The cut faces are darker than what lies behind them
    actors = [actor(hood.intersect(keep), "eceff1"), actor(tray.intersect(keep), "cfd8dc")]
    for part, colour in ([(hood, "64b5f6"), (tray, "546e7a")] + [(insert(x, y), INSERT) for y in (front, rear)]
                         + [(screw(x, y), SCREW) for y in (front, rear)]):
        actors.append(actor(part.intersect(face), colour))
    p = [os.path.join(out, f"joint-{i}.png") for i in range(2)]
    render(actors, (1, 0, 0), p[0], size=(1700, 900), view=((x, 50, 11), 92),
           labels=[("Hood front", (x, 1.5, 30)), ("Hood top", (x, 40, m.top_z(40) - 2)), ("Tray floor", m.tilted(x, 35, 1.5)),
                   ("Tray back", (x, 98.5, 0)), ("Front screw", m.tilted(x, front, -1)), ("Rear screw", m.tilted(x, rear, -1))])
    render(actors, (1, 0, 0), p[1], size=(1700, 900), view=((x, 8, 2.5), 20),
           labels=[("Hood boss", m.tilted(x, 9.7, 8)), ("M3 heat-set insert", m.tilted(x, front + 1.75, 6)), ("0.3 mm gap", m.tilted(x, 9.8, 3.15)),
                   ("Tray floor, 3 mm", m.tilted(x, 13, 1.5)), ("M3 x 8 screw", m.tilted(x, front, -1)), ("Hood front, 3 mm", (x, 1.5, 5)),
                   ("0.3 mm gap all round", (x, 3.15, 0.6))])
    stack(p, os.path.join(out, "joint.png"))


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "HW", "enclosure")
    with ProcessPoolExecutor(max_workers=2) as pool:
        for job in ([pool.submit(f, relay, folder) for f in (pictures, structure_pictures) for relay in (False, True)]
                    + [pool.submit(joint_picture, folder)]):
            job.result()
