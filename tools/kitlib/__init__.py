"""Small helpers shared by the routes' model kits and ground scripts: forms.py (lettering, flat faces, boxes, for street kits), mesh.py (boulders, people, colours, for placed models), ground.py (noise for shaping land).
New routes import from here, not from another route's folder; the older folders these came from (paris, falls, linncove, paine, hunza) still hand them on under their old names. Needs tools/ on sys.path, as every kit script sets it.
(The Blender scripts have their own kitlib.py beside them, tools/blender/*/kitlib.py: that is another thing, and no script uses both.)"""
