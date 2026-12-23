"""Render the enclosure to PNG. Usage: python render_enclosure.py [output_dir]"""
import math
import os
import sys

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


out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "HW", "enclosure")
hood, tray, parts = m.hood(), m.tray(), m.envelopes()
m.configure(False)
looks = {"alarm": "c62828", "power switch": "43a047", "ARM switch": "f9c800", "display": "7f1d1d", "board": "2e7d32", "Nano": "1565c0", "RTD amplifier": "1565c0"}
front = [actor(hood, "cfd8dc"), actor(tray, "78909c"), actor(solo(), "3a3f44"),
         actor(m.box(m.DISPLAY_X - 25, m.DISPLAY_X + 25, 1, 3, m.FRONT_Z - 9, m.FRONT_Z + 9), "4a0d0d")]
for x, c in ((m.POWER_X, "43a047"), (m.ARM_X, "f9c800")):
    front.append(actor(m.rod("y", 14, 3, (x, -3, m.FRONT_Z)), "b0bec5"))
    front.append(actor(m.rod("y", 6, 18, (x, -20, m.FRONT_Z)), c))
front.append(actor(m.rod("y", m.ALARM_FRONT, 9, (m.ALARM_X, -9, m.FRONT_Z)), "c62828"))
render(front, (-0.55, -1, 0.22), os.path.join(out, "enclosure-front.png"))
render(front, (-1, 0, 0), os.path.join(out, "enclosure-side.png"))
LIFT = 125
NAMES = {   # inside view: part -> label
    "power switch": "Power switch", "ARM switch": "ARM switch", "alarm": "Alarm (flashing buzzer)",
    "display": "Temperature display", "12 VDC connector": "12 VDC jack", "FLOAT connector": "Float connector",
    "RTD connector": "Temperature probe connector", "UNITS button": "Units button", "USB-C (floor)": "USB-C port",
    "RESET (floor)": "Reset button", "board": "Controller PCB", "Nano": "Arduino Nano",
    "RTD amplifier": "MAX31865 amplifier", "terminals": "Screw terminals", "board buzzer": "Board buzzer",
}


def in_hood(name):
    return name in ("power switch", "ARM switch", "alarm", "display") or name.endswith(("connector", "button"))


def spot(name):
    b = parts[name].val().BoundingBox()
    x, y, z = (b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2, b.zmax
    if name.endswith("connector"):
        x, z = b.xmin, (b.zmin + b.zmax) / 2
    if name == "board":
        x, y = b.xmin + 6, b.ymin + 3
    if name == "terminals":
        x = b.xmax - 12
    return x, y, z + (LIFT if in_hood(name) else 0)


shown = [n for n in parts if not n.startswith("bolt")]
render([actor(hood, "90a4ae", 0.22, LIFT), actor(tray, "78909c")]
       + [actor(parts[n], looks.get(n, "b0bec5"), lift=LIFT if in_hood(n) else 0) for n in shown],
       (-0.45, -1, 1.0), os.path.join(out, "enclosure-inside.png"), zoom=0.95, size=(1700, 1300),
       labels=[(NAMES[n], spot(n)) for n in shown if n in NAMES])
under = {"USB-C port": m.FLOOR_HOLES["USB-C"], "Reset button": m.FLOOR_HOLES["RESET"]}
sides = {"12 VDC jack": "12 VDC", "Float connector": "FLOAT", "Temperature probe connector": "RTD"}
render([actor(hood, "cfd8dc"), actor(tray, "78909c")], (-0.8, 1, -0.7), os.path.join(out, "enclosure-below.png"),
       zoom=0.85, labels=[(t, (h[0], h[1], 0)) for t, h in under.items()]
       + [(t, (0, m.LEFT_HOLES[k][0], m.LEFT_HOLES[k][1])) for t, k in sides.items()]
       + [("Tray screws (4)", (*m.corners()[2], 0)), ("Drain hole", (m.WIDTH / 2, m.DEPTH - m.WALL - 3, 0))])
