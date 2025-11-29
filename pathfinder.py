import json
import math
import cv2
import numpy as np
from heapq import heappush, heappop
import base64
import os
import difflib
import re

ROOT = os.path.dirname(__file__)
COORDS_PATH = os.path.join(ROOT, "static", "coords.json")
ROUTES_PATH = os.path.join(ROOT, "static", "routes.json")
IMG_PATH = os.path.join(ROOT, "static", "BMTC_MAP.png")
ORIG_IMG_W = 1951
ORIG_IMG_H = 1001

def load_coords():
    with open(COORDS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def load_routes():
    if not os.path.exists(ROUTES_PATH):
        return {}, []
    with open(ROUTES_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        return data, []
    if isinstance(data, list):
        mapping = {}
        records = []
        for rec in data:
            dest = None
            if isinstance(rec, dict):
                dest = rec.get("Destination") or rec.get("destination") or rec.get("BusStop")
                platform = rec.get("platform_no") or rec.get("platform") or rec.get("platform_no ")
            else:
                continue
            if dest is None:
                continue
            if platform is None:
                platform = ""
            platform = str(platform)
            kws = [t.lower() for t in re.split(r"\W+", str(dest)) if t.strip()]
            bus = rec.get("busroute_no") or rec.get("busroute") or rec.get("bus_no")
            mapping[str(dest)] = platform
            records.append({"Destination": str(dest), "platform_no": platform, "keywords": kws, "busroute_no": str(bus) if bus is not None else ""})
        return mapping, records
    return {}, []

def resolve_destination(destination_text, routes_map, records, coords):
    if not destination_text:
        return None
    dt = destination_text.strip()
    for k in coords.keys():
        if k.lower() == dt.lower():
            return k
    for k, v in routes_map.items():
        if isinstance(k, str) and k.lower() == dt.lower():
            return str(v)
    tokens = [t.strip().lower() for t in re.split(r"[,;]", dt) if t.strip()]
    if tokens and records:
        for r in records:
            dest = str(r.get("Destination", "")).lower()
            kws = r.get("keywords") or [t for t in re.split(r"\W+", dest) if t]
            if all(tok in kws for tok in tokens) or all(tok in dest for tok in tokens):
                return str(r.get("platform_no"))
    if tokens and routes_map:
        for k, v in routes_map.items():
            if not isinstance(k, str):
                continue
            kl = k.lower()
            if all(tok in kl for tok in tokens):
                return str(v)
    if records:
        choices = [r.get("Destination", "") for r in records]
        matches = difflib.get_close_matches(dt, choices, n=3, cutoff=0.5)
        if matches:
            match = matches[0]
            for r in records:
                if r.get("Destination") == match:
                    return str(r.get("platform_no"))
    km = [k for k in routes_map.keys() if isinstance(k, str)]
    matches2 = difflib.get_close_matches(dt, km, n=3, cutoff=0.5)
    if matches2:
        m = matches2[0]
        return str(routes_map.get(m))
    return None

def build_graph(coords, edges_list):
    graph = {}
    for a, b in edges_list:
        graph.setdefault(a, []).append(b)
        graph.setdefault(b, []).append(a)
    for node in coords:
        graph.setdefault(node, [])
    return graph

def scale_coords(coords, img_w, img_h):
    sx = img_w / ORIG_IMG_W
    sy = img_h / ORIG_IMG_H
    return {k: (v[0] * sx, v[1] * sy) for k, v in coords.items()}

def dist(a, b, scaled_coords):
    (x1, y1) = scaled_coords[a]
    (x2, y2) = scaled_coords[b]
    return math.hypot(x1 - x2, y1 - y2)

def a_star(start, goal, graph, scaled_coords):
    open_set = []
    heappush(open_set, (0, start))
    g = {node: float("inf") for node in scaled_coords}
    g[start] = 0
    f = {node: float("inf") for node in scaled_coords}
    f[start] = dist(start, goal, scaled_coords)
    parent = {node: None for node in scaled_coords}
    while open_set:
        _, current = heappop(open_set)
        if current == goal:
            path = []
            while current:
                path.append(current)
                current = parent[current]
            return list(reversed(path))
        for neighbor in graph.get(current, []):
            tentative_g = g[current] + dist(current, neighbor, scaled_coords)
            if tentative_g < g[neighbor]:
                parent[neighbor] = current
                g[neighbor] = tentative_g
                f[neighbor] = tentative_g + dist(neighbor, goal, scaled_coords)
                heappush(open_set, (f[neighbor], neighbor))
    return None

def find_nearest_bridge(comp_a, comp_b, scaled_coords):
    best = float('inf')
    best_pair = (None, None)
    for u in comp_a:
        ux, uy = scaled_coords[u]
        for v in comp_b:
            vx, vy = scaled_coords[v]
            d = math.hypot(ux - vx, uy - vy)
            if d < best:
                best = d
                best_pair = (u, v)
    return best_pair, best

def draw_pin(img_bgr, center, color_bgr, size=12):
    cx, cy = int(center[0]), int(center[1])
    cv2.circle(img_bgr, (cx, cy), size, color_bgr, -1, lineType=cv2.LINE_AA)
    pt1 = (cx - size, cy + int(size * 0.6))
    pt2 = (cx + size, cy + int(size * 0.6))
    pt3 = (cx, cy + int(size * 2.0))
    cv2.fillPoly(img_bgr, [np.array([pt1, pt2, pt3], dtype=np.int32)], color_bgr)
    cv2.circle(img_bgr, (cx, cy), size, (255, 255, 255), 2, lineType=cv2.LINE_AA)

def render_path_image(coord_path, scaled_coords, out_file_path=None):
    img = cv2.imread(IMG_PATH)
    if img is None:
        raise FileNotFoundError("Map image not found")
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    draw_bgr = cv2.cvtColor(img.copy(), cv2.COLOR_RGB2BGR)
    pts = [(int(round(x)), int(round(y))) for x, y in coord_path]
    if len(pts) >= 2:
        cv2.polylines(draw_bgr, [np.array(pts, dtype=np.int32)], False, (255, 0, 0), thickness=8, lineType=cv2.LINE_AA)
    cv2.circle(draw_bgr, pts[0], 12, (0, 255, 0), -1, lineType=cv2.LINE_AA)
    draw_pin(draw_bgr, pts[-1], (0, 0, 255), size=12)
    for p in pts[1:-1]:
        cv2.circle(draw_bgr, p, 6, (255, 255, 0), -1, lineType=cv2.LINE_AA)
    out_file_path = out_file_path or os.path.join(ROOT, "path_output.png")
    cv2.imwrite(out_file_path, draw_bgr)
    _, buf = cv2.imencode('.png', draw_bgr)
    b64 = base64.b64encode(buf).decode('ascii')
    return out_file_path, b64

def get_route(start_key, destination_text, auto_bridge=False):
    coords = load_coords()
    routes, records = load_routes()

    img = cv2.imread(IMG_PATH)
    if img is None:
        raise FileNotFoundError("Map image not found")

    h_img, w_img = img.shape[:2]
    scaled_coords = scale_coords(coords, w_img, h_img)

    edges_list = [
        ("1", "2"), ("2", "3"), ("3", "4"), ("4", "4A"), ("4A", "4B"),
        ("5", "6"), ("6", "7"), ("7", "8"), ("8", "9"), ("9", "10"),
        ("10", "11"), ("11", "12"), ("12", "13"),("13", "14"),
        ("14", "14A"), ("14A", "15"),("15","16"), ("2","9"),("3","8"),("4","7"),("4","6"),
        ("16", "17"), ("17", "18"),
        ("19", "20"), ("20", "21"), ("21", "22"), ("22", "23"),
        ("23", "24"), ("24", "25"),
        ("26", "27"), ("27", "28"), ("28", "29"), ("31", "18"),
        ("30", "31"),("10","1"),
        ("32", "31"),

        # connections for terminals 101–105
        ("101", "18"), ("101", "31"), ("101", "4B"), ("101", "1"),
        ("101", "10"), ("101", "11"), ("101", "28"),

        ("102", "18"), ("102", "31"), ("102", "4B"), ("102", "1"),
        ("102", "10"), ("102", "11"), ("102", "28"),("102","32"),

        ("103", "18"), ("103", "31"), ("103", "4B"), ("103", "1"),
        ("103", "10"), ("103", "11"), ("103", "28"),("103","19"),

        ("104", "18"), ("104", "31"), ("104", "4B"), ("104", "1"),
        ("104", "10"), ("104", "11"), ("104", "28"),

        ("105", "18"), ("105", "31"), ("105", "4B"), ("105", "1"),
        ("105", "10"), ("105", "11"), ("105", "28"),

        ("4B", "18"),
        ("4A", "6"),

        ("5", "10"), ("10", "12"), ("12", "14"), ("14", "16"),
        ("9", "13"),
        ("15", "16"), ("13", "14"),
        ("17", "19")
    ]

    graph = build_graph(coords, edges_list)

    # Resolve the destination to a platform node
    dest_node = resolve_destination(destination_text, routes, records, coords)

    if start_key not in coords:
        raise KeyError(f"Start key '{start_key}' not found in coords.json")

    if dest_node is None:
        raise KeyError(f"Destination '{destination_text}' could not be resolved to a platform node")

    graph.setdefault(start_key, [])
    graph.setdefault(dest_node, [])

    # Run A*
    path = a_star(start_key, dest_node, graph, scaled_coords)

    # Auto-bridge if disconnected
    if path is None and auto_bridge:
        def component_nodes(s):
            seen = set()
            stack = [s]
            while stack:
                u = stack.pop()
                if u in seen:
                    continue
                seen.add(u)
                for v in graph.get(u, []):
                    if v not in seen:
                        stack.append(v)
            return seen

        comp_start = component_nodes(start_key)
        comp_goal = component_nodes(dest_node)

        (u, v), d = find_nearest_bridge(comp_start, comp_goal, scaled_coords)
        if u and v:
            graph.setdefault(u, []).append(v)
            graph.setdefault(v, []).append(u)
            path = a_star(start_key, dest_node, graph, scaled_coords)

    if path is None:
        return {"nodes": None, "coords": None, "image_b64": None, "error": "no_path"}

    # Convert node names → scaled coordinates
    coord_path = [scaled_coords[n] for n in path]

    # Render path on map
    out_file, b64 = render_path_image(coord_path, scaled_coords)

    # ----------------------------------------------------------
    # 🔥 CORRECT BUS NUMBER FILTERING HERE
    # ----------------------------------------------------------
    search_text = destination_text.strip().lower()
    bus_routes = []

    for r in records:
        dest_text = str(r.get("Destination", "")).lower()

        # If user-typed destination text is inside this record's destination
        if search_text in dest_text:
            br = r.get("busroute_no") or r.get("bus_no") or r.get("busroute")
            if br:
                bus_routes.append(str(br))

    # Remove duplicates
    bus_routes = list(dict.fromkeys(bus_routes))
    # ----------------------------------------------------------

    return {
        "nodes": path,
        "coords": coord_path,
        "image_b64": b64,
        "image_file": out_file,
        "bus_routes": bus_routes
    }
