# FreeCAD mechanical design projects

Two parametric mechanical designs by Allan Kiplagat, built with FreeCAD 26.3.

## 1. Harmonic drive (strain-wave gear)

![Harmonic drive assembly](harmonic-drive/Assembly_render.png)
![Exploded view](harmonic-drive/Exploded_render.png)

A cup-type component set with a 60 mm flexspline, shown at 100:1 (200 and 202 teeth).

- One `VarSet` drives every dimension, and 13 guard expressions limit bad inputs.
- No 3D feature refers to a generated face, edge or vertex.
- The flexspline is modelled both round (as manufactured) and oval (as installed).
- 11 rebuild tests passed, covering ratios from 50:1 to 160:1. Results are in [Rebuild_stress_test.csv](harmonic-drive/Rebuild_stress_test.csv).
- [Drawings (PDF)](harmonic-drive/Harmonic_Drive_drawings.pdf): flexspline section with datums, exploded view with BOM, assembly and tooth mesh.
- STEP AP214 and IFC exports are included. The IFC is a mesh.

To change the ratio, open `Harmonic_Drive.FCStd`, edit `ratio_in` under Parameters and recompute. The written notes on the drawing sheets are for 100:1.

**Limits:** straight 30° tooth flanks, not a commercial profile. Rim stress and axial stiffness are hand-formula estimates, not FEA. There is no torque or fatigue rating, and the bearing cage is left out.

## 2. Inline-4 crankshaft

![Crankshaft in FreeCAD](crankshaft/Crankshaft_in_FreeCAD.png)
![Section through the oil drillings](crankshaft/Crankshaft_section.png)

A five-main-bearing crankshaft with an 86 mm stroke, about 18.6 kg in steel.

- Spreadsheet-driven, with fully constrained sketches.
- One throw is modelled, then rotated and mirrored to make the other three.
- Journal fillets, angled oil drillings, keyway, threaded holes and pilot bore.

FreeCAD 26.3 does not refresh this model after a spreadsheet edit once the file has been reopened. Run this in the Python console:

```python
[o.touch() for o in App.ActiveDocument.Objects]; App.ActiveDocument.recompute()
```

**Limits:** dimensions are typical values for an engine of about 2 litres. Stress, fatigue, torsional vibration and tolerances have not been checked.

## Rebuilding from the scripts

In the FreeCAD Python console, using the full path to the script:

```python
exec(open("/path/to/build_harmonic_drive.py").read())
```

Each script saves a new model in your home folder.
