# 🧭 MtaaGuide — Smart Hyper-Local Town Discovery

**MtaaGuide** is a keyless, open-source geospatial web application built with **Python**, **Streamlit**, and **Folium** to help people discover shops, everyday services, and public amenities around town—complete with practical local details like **M-Pesa payment support**, **price tiers**, **transit/boda access**, **community tips**, and **errand route planning**.

## ✨ Key Features

- **Interactive Multi-Basemap Map:** Switch seamlessly between **OpenStreetMap**, **CartoDB Voyager**, and **Esri Satellite** imagery with rich popups showing hours, pricing, payment methods, access notes, and latest community tips.
- **Hyper-Local Filtering:** Search by keyword or need, and filter by **Category** (*Shopping & Goods*, *Services*, *Public Amenities*), **Price Tier**, or **M-Pesa Accepted Only**.
- **Community Pulse & Live Tips:** Upvote helpful spots and post quick local tips (e.g., peak hours, stock arrivals, or queue notes).
- **Smart Errand Planner:** Build a multi-stop errand list, remove individual stops, view the connected route on a map, and estimate straight-line travel distance.
- **Click-to-Pin Spot Submission:** Click anywhere on the map to capture coordinates and add new town spots to `mtaaguide_spots.json`.
- **CSV Export:** Download filtered spots directly from the Smart Directory tab.

## 🛠️ Tech Stack

- **Frontend / App Framework:** Streamlit
- **Mapping & Spatial:** Folium, `streamlit-folium`
- **Data Handling:** Pandas, JSON local persistence
- **Basemaps:** OpenStreetMap, CartoDB, Esri World Imagery (no API keys required)

## 📁 Repository Structure

```text
mtaaguide/
├── app.py                # Main Streamlit application
├── requirements.txt      # Python dependencies
├── README.md             # Project documentation
└── mtaaguide_spots.json  # Auto-generated local data store for spots & tips