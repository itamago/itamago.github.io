import math
# The board is the same in the units of the world, whatever the place (boards.py) ; metres of the room = scale * units
SCALE = {"tea": 0.2200, "class": 0.3036, "bar": 0.2200}
EYE, LOOK = (-3.75, 2.0, 8.1), (-1.25, 1.0, -5.45)
SCENES = {"tea": ("TeaRoom", "Autumn", 96+13.0), "class": ("Classroom", "Spring", 96+9.6), "bar": ("CyberBar", "Spring", 96+22.5)}
def focus(name): return SCALE[name] * math.dist(EYE, (0, 0, 0)) * 0.97
