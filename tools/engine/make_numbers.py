"""Makes numbers.json with a compiled engine_check.cpp: python make_numbers.py ./engine_check"""
import json
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TURNS = [(0.1, 0, 0, 1), (0, -0.1, 0, 1), (0.1, 0, 0, 0), (0, -0.1, 0, 0), (0, 0, -0.1, 0)]        # as in head_look_camera.script

random.seed(5)
cases = []
for n in range(60):
    pitch, world, hud = random.uniform(-1.2, 1.2), random.uniform(50, 90), random.uniform(25, 50)
    size = (0.5, 5, 20)[n % 3]
    cases.append([pitch, world, hud, *[random.uniform(-size, size) for _ in TURNS]])
cases[0][3:] = [1, 1, 1, 1, 1]                      # strength 1 is a case of its own in the engine
text = "\n".join(" ".join(map(str, c[:3])) + " " + " ".join("%s %s %s %s %s" % (*t[:3], s, t[3]) for t, s in zip(TURNS, c[3:])) for c in cases)
out = subprocess.run([sys.argv[1]], input=text, capture_output=True, text=True, check=True).stdout.split("\n")[:-1]
rows = [{"in": [round(v, 6) for v in c], "out": [float(v) for v in o.split()]} for c, o in zip(cases, out)]
with open(os.path.join(HERE, "numbers.json"), "w") as f:
    f.write("[\n" + ",\n".join(json.dumps(r) for r in rows) + "\n]\n")
print(len(rows), "cases")
