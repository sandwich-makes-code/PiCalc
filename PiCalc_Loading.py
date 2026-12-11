import math
import subprocess
import sys
import time
from pathlib import Path

radius = 6
width = radius * 4 + 1
height = radius * 2 + 1
dots = [[" "] * width for _ in range(height)]

for i in range(8):
    angle = math.radians(i * 45 - 90)
    x = round(width // 2 + 2 * radius * math.cos(angle))
    y = round(height // 2 + radius * math.sin(angle))
    dots[y][x] = "\u2022"

print(" ")
print("\n".join("".join(row).rstrip() for row in dots))
print(" ")
print("    Welcome to PiCalc!")
print(" ")

time.sleep(1.1)
main_script = Path(__file__).resolve().with_name("PiCalc_Main.py")
subprocess.run([sys.executable, str(main_script)], check=True)