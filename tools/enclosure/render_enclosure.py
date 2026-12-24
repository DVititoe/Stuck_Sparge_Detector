"""Render the enclosure to PNG. Usage: python render_enclosure.py [output_dir]"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import vtk
from PIL import Image, ImageDraw, ImageFont

import make_enclosure as m


def actor(shape, colour, opacity=1.0, lift=0.0):
    pts, tris = shape.val().tessellate(0.1, 0.2)
    points, cells = vtk.vtkPoints(), vtk.vtkCellArray()
    for p in pts:
        points.InsertNextPoint(p.x, p.y, p.z + lift)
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
            draw.text((tx, ty - 15), text, fill="#111111", font=font)
    img.save(path)


def render(actors, camera, path, zoom=1.25, size=(1400, 1000), labels=()):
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


def in_hood(name):
    return name in ("power switch", "ARM switch", "alarm", "display") or name.endswith(("VDC connector", "FLOAT connector",
                                                                                        "RTD connector", "button"))


def spot(name, part):
    """Where a label's line ends on a part."""
    b = part.val().BoundingBox()
    x, y, z = (b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2, b.zmax
    if in_hood(name) and name.endswith("connector"):
        x, z = b.xmin, (b.zmin + b.zmax) / 2
    if name == "board":
        x, y = b.xmin + 6, b.ymin + 3
    if name == "terminals":
        x = b.xmax - 12
    return x, y, z + (LIFT if in_hood(name) else 0)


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
           + [actor(parts[n], LOOKS.get(n, "b0bec5"), lift=LIFT if in_hood(n) else 0) for n in shown],
           (-0.45, -1, 1.0), prefix + "-inside.png", zoom=0.95, size=(1700, 1300),
           labels=[(NAMES[n], spot(n, parts[n])) for n in shown if n in NAMES])

    sides = {"12 VDC jack": "12 VDC", "Float connector": "FLOAT"}
    under = {}
    if not relay:
        sides["Temperature probe connector"] = "RTD"
        under = {"USB port": m.FLOOR_HOLES["USB"], "Reset button": m.FLOOR_HOLES["RESET"]}
    render([actor(hood, "cfd8dc"), actor(tray, "78909c")], (-0.8, 1, -0.7), prefix + "-below.png",
           zoom=0.85, labels=[(t, (h[0], h[1], 0)) for t, h in under.items()]
           + [(t, (0, m.LEFT_HOLES[k][0], m.LEFT_HOLES[k][1])) for t, k in sides.items()]
           + [("Tray screws (4)", (*m.corners()[2], 0)), ("Drain hole", (m.WIDTH / 2, m.DEPTH - m.WALL - 3, 0))])


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "HW", "enclosure")
    with ProcessPoolExecutor(max_workers=2) as pool:
        for job in [pool.submit(pictures, relay, folder) for relay in (False, True)]:
            job.result()
