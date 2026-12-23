"""Render the enclosure to PNG. Usage: python render_enclosure.py [output_dir]"""
import math
import os
import sys

import vtk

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


def render(actors, camera, path, zoom=1.25, size=(1400, 1000)):
    ren = vtk.vtkRenderer()
    ren.SetBackground(1, 1, 1)
    for a in actors:
        ren.AddActor(a)
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetMultiSamples(8)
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


def solo():
    """Rough stand-in for the lower part of the Solo panel."""
    d = 118.0
    return m.side_profile(0, m.WIDTH, [(0, m.HEIGHT), (d, m.top_z(d)), (d + 90 * m.SLOPE, m.HEIGHT + 60),
                                       (0, m.HEIGHT + 60)])


out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "HW", "enclosure")
hood, tray, parts = m.hood(), m.tray(), m.envelopes()
black = "3a3f44"
looks = {"siren": "c62828", "power switch": "43a047", "ARM switch": "f9c800", "board": "2e7d32",
         "Nano": "1565c0", "RTD amplifier": "1565c0", "low board parts": "9e9e9e"}
front = [actor(hood, "cfd8dc"), actor(tray, "78909c"), actor(solo(), black),
         actor(m.box(m.DISPLAY_X - 25.4, m.DISPLAY_X + 25.4, 1, 3, m.FRONT_Z - 9, m.FRONT_Z + 9), "4a0d0d"),
         actor(m.rod("y", m.SIREN_BODY, 6, (m.SIREN_X, -6, m.FRONT_Z)), "c62828")]
for x, c in ((m.POWER_X, "43a047"), (m.ARM_X, "f9c800")):
    front.append(actor(m.rod("y", 14, 3, (x, -3, m.FRONT_Z)), "b0bec5"))
    front.append(actor(m.rod("y", 6, 18, (x, -20, m.FRONT_Z)), c))
render(front, (-0.55, -1, 0.22), os.path.join(out, "enclosure-front.png"))
render(front, (-1, 0, 0), os.path.join(out, "enclosure-side.png"))
render([actor(hood, "cfd8dc", lift=75), actor(tray, "78909c")]
       + [actor(p, looks.get(n, "b0bec5")) for n, p in parts.items() if n in m.ON_BOARD],
       (0.9, 1, 0.75), os.path.join(out, "enclosure-inside.png"), zoom=0.95)
