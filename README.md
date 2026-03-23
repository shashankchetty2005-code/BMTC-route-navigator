# 🚌 BMTC Smart Bus Stand Navigator
<p align="center">
  <img src="static/BMTC_MAP.png" alt="BMTC Bus Stand" width="800">
</p>

> Navigate complex bus stands like Majestic with precision — find platforms, routes, and paths instantly using an intelligent map-based system.

---

## 🚧 Project Status

⚡ This project is **actively under development**.
Advanced features like real-time tracking, smarter search, and AI-based routing are being continuously improved.

---

## 📌 Problem Statement

Large bus stations like **Majestic (BMTC/KSRTC)** are highly confusing, especially for:

* First-time visitors
* Tourists
* Students and daily commuters

### Current Problems:

* ❌ No digital indoor navigation
* ❌ Difficult to locate correct platforms
* ❌ Bus routes are scattered and unclear
* ❌ Time wasted searching and asking people
* ❌ High chance of missing buses

This results in **inefficient travel, confusion, and frustration**.

---

## 💡 Solution

BMTC Smart Navigator provides a **map-based intelligent navigation system**:

* Enter **Start Point + Destination**
* System calculates:

  * 📍 Exact platform location
  * 🧭 Shortest walking path
  * 🚌 Relevant bus numbers

It transforms a chaotic bus stand into a **structured, navigable system**.

---

## ⚙️ Features

* 🗺️ Custom BMTC map-based navigation system
* 🧭 Shortest path using **A* Algorithm**
* 🔍 Smart destination search with **auto-suggestions**
* 📍 Platform-to-platform route visualization
* 🚌 Accurate **bus number filtering based on destination**
* 🎯 Real-time route highlighting on map image
* 🧠 Intelligent destination matching (fuzzy logic)
* 💻 Clean web-based UI using Flask

---

## 🧠 How It Works

1. User selects:

   * Start Point (Terminal / Metro / etc.)
   * Destination (via smart suggestions)

2. System Processing:

   * Matches destination from dataset
   * Converts it to platform number
   * Runs A* algorithm on graph

3. Output:

   * 📍 Platform route (visual chain)
   * 🗺️ Path drawn on BMTC map
   * 🚌 Filtered bus numbers

---

## 📂 Project Structure

```
BMTC_Navigator/
├── static/
│   ├── input.css
│   ├── output.css
│   ├── script.js
│   ├── BMTC_MAP.png
│   ├── coords.json
│   └── routes.json
│
├── templates/
│   ├── input.html
│   └── output.html
│
├── app.py
├── pathfinder.py
└── README.md
```

---

## 🛠️ Tech Stack

* **Frontend:** HTML, CSS, JavaScript
* **Backend:** Python (Flask)
* **Algorithms:** A* Pathfinding
* **Data Handling:** JSON
* **Image Processing:** OpenCV
* **Search Logic:** Fuzzy Matching + Keyword Parsing

---

## 🚀 Installation

```bash
git clone https://github.com/your-username/bmtc-navigator.git
cd bmtc-navigator
pip install flask opencv-python numpy
```

---

## ▶️ Usage

```bash
python app.py
```

Open in browser:

```
http://127.0.0.1:5000/
```

---

## 🎯 Results / Output

Users get:

* 🧭 Visual path to destination platform
* 📍 Platform sequence (step-by-step navigation)
* 🚌 Relevant bus numbers only (no clutter)
* 🗺️ Clean map-based navigation view

---

## ⚠️ Limitations

* Works on predefined BMTC map (not real-world GPS map)
* Requires accurate dataset (routes.json)
* Destination matching depends on text similarity
* No real-time crowd or bus tracking yet

---

## 🔮 Future Improvements

* 📍 Real-time GPS integration (live user position on map)
* 🧠 AI-based destination prediction & smart routing
* 🎤 Voice input for navigation
* 📱 Mobile-friendly UI / Android app
* 🌐 Multi-language support (Kannada + English)
* 📊 Bus timing & live tracking integration
* 🧭 Indoor navigation accuracy improvement using sensors

---

## 🔥 Key Highlights

* Solves a **real-world Indian transportation problem**
* Fully custom-built navigation system (no Google Maps dependency)
* Combines **graph algorithms + UI + real data**
* Scalable for airports, campuses, malls

---

## 👨‍💻 Author

**Shashank Chetty**
GitHub: https://github.com/shashankchetty2005-code

---

## ⭐ Support

If you find this project useful:

* ⭐ Star this repository
* 🍴 Fork and improve
* 🚀 Share with others

---

## 📜 License

This project is for educational and research purposes.
