import cv2
import math
import json
import numpy as np
import difflib
import re
import base64
import os
from heapq import heappush, heappop

# -------------------------------------------------------
# 1. LOAD MAP IMAGE (Skip plt and webbrowser)
# -------------------------------------------------------

img = cv2.imread("BMTC_MAP.png")
if img is None:
    raise FileNotFoundError("Image not found. Check the file name and folder location!")
img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

with open("coords.json", "r", encoding="utf-8") as f:
    coords = json.load(f)

ORIG_IMG_W = 1951
ORIG_IMG_H = 1001
h_img, w_img = img.shape[:2]
scale_x = w_img / ORIG_IMG_W
scale_y = h_img / ORIG_IMG_H
scaled_coords = {k: (v[0] * scale_x, v[1] * scale_y) for k, v in coords.items()}

def draw_pin(img_bgr, center, color_bgr, size=12):
    cx, cy = int(center[0]), int(center[1])
    cv2.circle(img_bgr, (cx, cy), size, color_bgr, -1, lineType=cv2.LINE_AA)
    pt1 = (cx - size, cy + int(size * 0.6))
    pt2 = (cx + size, cy + int(size * 0.6))
    pt3 = (cx, cy + int(size * 2.0))
    cv2.fillPoly(img_bgr, [np.array([pt1, pt2, pt3], dtype=np.int32)], color_bgr)
    cv2.circle(img_bgr, (cx, cy), size, (255, 255, 255), 2, lineType=cv2.LINE_AA)

edges_list = [
    ("1", "2"),("1", "10"),("2", "3"), ("3", "4"), ("4", "4A"), ("4A", "4B"),
    ("5", "6"), ("6", "7"), ("7", "8"), ("8", "9"),("10", "11"), ("11", "12"), ("12", "13"),
    ("10", "11"),("11", "28"),("14", "14A"), ("14A", "15"),
    ("16", "17"), ("17", "18"),("19", "20"), ("20", "21"),
    ("21", "22"), ("22", "23"), ("23", "24"), ("24", "25"),
    ("26", "27"), ("27", "28"), ("28", "29"),("30", "31"),("3", "8"),("8", "14"),
    ("14", "23"),("Terminal 2","11"),("32", "31"),("31","19"),
    ("31","18"),("4B", "18"),("4A", "6"),("5", "10"), ("10", "12"),
    ("12", "14"), ("14", "16"),("9", "13"),("15", "16"), ("13", "14"),
    ("17", "19")
]

graph = {}
for a, b in edges_list:
    graph.setdefault(a, []).append(b)
    graph.setdefault(b, []).append(a)

for node in scaled_coords:
    graph.setdefault(node, [])

for node in list(scaled_coords.keys()):
    if not graph[node]:
        x1, y1 = scaled_coords[node]
        nearest = None
        best = float('inf')
        for other, (x2, y2) in scaled_coords.items():
            if other == node:
                continue
            d = math.hypot(x1 - x2, y1 - y2)
            if d < best:
                best = d
                nearest = other
        if nearest is not None:
            graph[node].append(nearest)
            graph[nearest].append(node)

def dist(a, b):
    (x1, y1) = scaled_coords[a]
    (x2, y2) = scaled_coords[b]
    return math.hypot(x1 - x2, y1 - y2)

def a_star(start, goal):
    open_set = []
    heappush(open_set, (0, start))
    g = {node: float("inf") for node in coords}
    g[start] = 0
    f = {node: float("inf") for node in coords}
    f[start] = dist(start, goal)
    parent = {node: None for node in coords}
    while open_set:
        _, current = heappop(open_set)
        if current == goal:
            path = []
            while current:
                path.append(current)
                current = parent[current]
            return list(reversed(path))
        for neighbor in graph.get(current, []):
            tentative_g = g[current] + dist(current, neighbor)
            if tentative_g < g[neighbor]:
                parent[neighbor] = current
                g[neighbor] = tentative_g
                f[neighbor] = tentative_g + dist(neighbor, goal)
                heappush(open_set, (f[neighbor], neighbor))
    return None

# --- REMOVE ALL TERMINAL, INTERACTIVE, MATPLOTLIB, WEBBROWSER, AND OS LAUNCH CODE BELOW ---
# Comment out or delete `prompt_node`, `prompt_destination`, serve_image_and_open, and all `if __name__ == "__main__"` logic.
#
# If using for web, only call a_star(), draw_pin(), etc directly in API/Flask code with provided arguments.
#

# -------------------------
# This script should now only be used as an importable module. 
# Use these functions inside a Flask or FastAPI handler.
# If you need demo/test code, write it as a separate file or as a web route.
# -------------------------
