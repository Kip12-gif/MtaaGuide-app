import json
import math
import os
import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

st.set_page_config(
    page_title="MtaaGuide | Smart Town Discovery",
    page_icon="🧭",
    layout="wide",
)

# ==============================================================================
# 🎨 POLISHED SLATE & EMERALD DESIGN SYSTEM
# ==============================================================================
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

.stApp {
    background-color: #F8FAFC;
    background-image: radial-gradient(#CBD5E1 0.75px, transparent 0.75px);
    background-size: 28px 28px;
    color: #0F172A;
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-style: normal !important;
}

h1, h2, h3, h4 {
    font-family: 'Outfit', sans-serif !important;
    font-style: normal !important;
}

.hero-card {
    background: linear-gradient(125deg, #064E3B 0%, #047857 52%, #10B981 100%);
    padding: 2.1rem 2.4rem;
    border-radius: 18px;
    color: #FFFFFF;
    margin-bottom: 1.4rem;
    box-shadow: 0 12px 28px rgba(4, 120, 87, 0.18);
    border: 1px solid rgba(255, 255, 255, 0.14);
}
.hero-pill {
    display: inline-block;
    background: rgba(255, 255, 255, 0.16);
    color: #ECFDF5;
    font-size: 0.78rem;
    font-weight: 600;
    padding: 4px 12px;
    border-radius: 999px;
    margin-bottom: 0.7rem;
    letter-spacing: 0.02em;
}
.hero-card h1 {
    color: #FFFFFF !important;
    font-size: 2.5rem;
    font-weight: 800;
    margin: 0;
    letter-spacing: -0.03em;
    line-height: 1.15;
}
.hero-card p {
    color: #D1FAE5 !important;
    font-size: 1.05rem;
    margin: 0.6rem 0 0 0;
    max-width: 780px;
}

.spot-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #10B981;
    border-radius: 14px;
    padding: 1.25rem 1.45rem;
    margin-bottom: 0.75rem;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
    transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
}
.spot-card:hover {
    border-color: #059669;
    border-left-color: #059669;
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.07);
}
.spot-title {
    margin: 0.55rem 0 0.25rem 0;
    color: #0F172A !important;
    font-size: 1.2rem;
    font-weight: 700;
}
.spot-desc {
    margin: 0 0 0.65rem 0;
    color: #334155;
    font-size: 0.96rem;
    line-height: 1.5;
}
.spot-meta {
    color: #64748B;
    font-size: 0.84rem;
}

.badge {
    display: inline-block;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 600;
    border-radius: 999px;
    margin-right: 6px;
    margin-bottom: 4px;
}
.badge-cat { background: #ECFDF5; color: #047857; border: 1px solid #A7F3D0; }
.badge-pay { background: #EFF6FF; color: #1D4ED8; border: 1px solid #BFDBFE; }
.badge-price { background: #FEF3C7; color: #B45309; border: 1px solid #FDE68A; }
.badge-transit { background: #F1F5F9; color: #334155; border: 1px solid #CBD5E1; }

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    margin-bottom: 0.8rem;
}
.stTabs [data-baseweb="tab"] {
    background-color: #E2E8F0 !important;
    border-radius: 10px !important;
    padding: 10px 18px;
    font-weight: 600;
    color: #334155 !important;
    border: 1px solid transparent;
}
.stTabs [aria-selected="true"] {
    background-color: #059669 !important;
    color: #FFFFFF !important;
    border-color: #047857;
}
.stTabs [aria-selected="true"] p {
    color: #FFFFFF !important;
}

div.stButton > button, div.stDownloadButton > button {
    background-color: #0F172A;
    color: #FFFFFF;
    border-radius: 8px;
    font-weight: 600;
    border: none;
    transition: background-color 0.18s ease, transform 0.15s ease;
}
div.stButton > button:hover, div.stDownloadButton > button:hover {
    background-color: #059669;
    color: #FFFFFF;
}

[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 0.9rem 1.1rem;
    border-radius: 12px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.03);
}
[data-testid="stMetricValue"] {
    color: #059669 !important;
    font-weight: 800 !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# ==============================================================================
# 📂 DATA STORAGE & HELPERS
# ==============================================================================
DATA_FILE = "mtaaguide_spots.json"

DEFAULT_SPOTS = [
    {
        "id": 1,
        "name": "Central Fresh Market",
        "category": "Shopping & Goods",
        "subcategory": "Fresh Produce & Groceries",
        "lat": -1.2647,
        "lon": 36.8028,
        "hours": "6:30 AM – 8:30 PM",
        "price_tier": "Budget",
        "payment": ["M-Pesa", "Cash"],
        "transit": "Matatu Route & Boda Stage",
        "description": "Best morning prices for vegetables, cereals, and household basics.",
        "upvotes": 24,
        "notes": ["Best stock arrives before 8:00 AM", "Clean stalls near Gate B"],
    },
    {
        "id": 2,
        "name": "Westside Mall & Arcade",
        "category": "Shopping & Goods",
        "subcategory": "Retail, Clothes & Electronics",
        "lat": -1.2673,
        "lon": 36.8112,
        "hours": "9:00 AM – 9:00 PM",
        "price_tier": "Mid-Range",
        "payment": ["M-Pesa", "Card", "Cash"],
        "transit": "Parking & Matatu Drop-off",
        "description": "Supermarket, pharmacies, electronics shops, and quick food court.",
        "upvotes": 31,
        "notes": ["Free 1st hour parking", "24/7 ATM inside ground floor"],
    },
    {
        "id": 3,
        "name": "QuickFix Tech & Print Hub",
        "category": "Services",
        "subcategory": "Phone/Laptop Repair & Cyber",
        "lat": -1.2655,
        "lon": 36.8065,
        "hours": "8:00 AM – 7:00 PM",
        "price_tier": "Budget",
        "payment": ["M-Pesa", "Cash"],
        "transit": "Boda-Friendly",
        "description": "Screen repairs, laptop servicing, binding, and express printing.",
        "upvotes": 17,
        "notes": ["Fast 30-min phone screen swap"],
    },
    {
        "id": 4,
        "name": "Civic 24/7 Clinic & Chemist",
        "category": "Services",
        "subcategory": "Healthcare & Pharmacy",
        "lat": -1.2621,
        "lon": 36.8049,
        "hours": "Open 24 Hours",
        "price_tier": "Mid-Range",
        "payment": ["M-Pesa", "Card", "Cash"],
        "transit": "Parking & Ambulance Bay",
        "description": "Outpatient consultation, lab tests, and well-stocked pharmacy.",
        "upvotes": 42,
        "notes": ["Short wait times on weekday afternoons"],
    },
    {
        "id": 5,
        "name": "Town Square Green Park",
        "category": "Public Amenities",
        "subcategory": "Park, Seating & Restrooms",
        "lat": -1.2638,
        "lon": 36.8091,
        "hours": "6:00 AM – 7:00 PM",
        "price_tier": "Free",
        "payment": ["Free"],
        "transit": "Walkable from Main Stage",
        "description": "Shaded benches, walking tracks, drinking water tap, and public washrooms.",
        "upvotes": 19,
        "notes": ["Quiet spot for lunch breaks"],
    },
    {
        "id": 6,
        "name": "Central Matatu & Boda Terminus",
        "category": "Public Amenities",
        "subcategory": "Transport Hub & ATMs",
        "lat": -1.2684,
        "lon": 36.8034,
        "hours": "5:00 AM – 11:00 PM",
        "price_tier": "Budget",
        "payment": ["Cash", "M-Pesa"],
        "transit": "Main Transit Hub",
        "description": "Direct connections across town, safe boda stage, and mobile money agents.",
        "upvotes": 28,
        "notes": ["Peak rush between 5:30 PM – 7:00 PM"],
    },
]


def load_spots():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return DEFAULT_SPOTS.copy()


def save_spots(spots):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(spots, f, indent=2)


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(