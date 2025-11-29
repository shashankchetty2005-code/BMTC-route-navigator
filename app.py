from flask import Flask, request, jsonify, send_from_directory, abort, render_template
import os
import pathfinder  # Make sure pathfinder.py is next to this file

app = Flask(
    __name__,
    static_folder="static",
    template_folder="templates"   # ✅ Added this for input.html + output.html
)

ROOT_DIR = os.path.dirname(__file__)
STATIC_DIR = os.path.join(ROOT_DIR, "static")

# -------------------------------------------
# ✅ Serve input.html from templates folder
# -------------------------------------------
@app.route("/", methods=["GET"])
def index():
    return render_template("input.html")  # 👈 NO file reading. Use templates properly.


# --------------------------------------------------
# ✅ POST route for pathfinding (UNCHANGED)
# --------------------------------------------------
@app.route("/navigate", methods=["POST"])
def navigate():
    start = request.form.get("startPoint")
    destination = request.form.get("destination")

    result = pathfinder.get_route(start, destination)

    if result.get("error"):
        return "No path found", 404

    return render_template(
        "output.html",
        nodes=result["nodes"],
        bus_routes=result["bus_routes"],
        image_b64=result["image_b64"]
    )


# --------------------------------------------------
# Static files route (UNCHANGED)
# --------------------------------------------------
@app.route("/static/<path:filename>")
def staticfiles(filename):
    return send_from_directory(STATIC_DIR, filename)

# --------------------------------------------------
# Optional map loader (UNCHANGED)
# --------------------------------------------------
@app.route("/map.png")
def map_image():
    img_path = os.path.join(ROOT_DIR, "BMTC_MAP.png")
    if not os.path.exists(img_path):
        fallback = os.path.join(ROOT_DIR, "map.png")
        if os.path.exists(fallback):
            return send_from_directory(ROOT_DIR, "map.png")
        abort(404, "Map image not found")
    return send_from_directory(ROOT_DIR, "BMTC_MAP.png")
@app.route("/suggest")
def suggest():
    query = request.args.get("q", "").strip().lower()
    if not query:
        return jsonify([])

    _, records = pathfinder.load_routes()

    suggestions = set()

    for r in records:
        full_dest = str(r.get("Destination", "")).strip()

        # SPLIT by comma and strip spaces
        parts = [p.strip() for p in full_dest.split(",")]

        for place in parts:
            if place.lower().startswith(query) or query in place.lower():
                suggestions.add(place)

    # convert set → list, return max 10
    return jsonify(list(suggestions)[:10])



if __name__ == "__main__":
    app.run(debug=True)
