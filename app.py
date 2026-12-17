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
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


if "spots" not in st.session_state:
    st.session_state.spots = load_spots()
if "errand_list" not in st.session_state:
    st.session_state.errand_list = []

CATEGORY_COLORS = {
    "Shopping & Goods": "green",
    "Services": "blue",
    "Public Amenities": "orange",
}

BASEMAPS = {
    "OpenStreetMap": ("OpenStreetMap", "OpenStreetMap"),
    "CartoDB Voyager": ("CartoDB voyager", "CartoDB"),
    "Satellite (Esri)": (
        "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        "Esri World Imagery",
    ),
}

# ==============================================================================
# 🧭 SIDEBAR: HYPER-LOCAL FILTERS
# ==============================================================================
with st.sidebar:
    st.markdown("## 🧭 MtaaGuide")
    st.caption("Hyper-local town discovery, powered by the community.")
    st.divider()

    search_query = st.text_input(
        "🔍 Search spots or needs", placeholder="e.g., M-Pesa, fresh, repair, park"
    )

    selected_cats = st.multiselect(
        "📂 Category",
        ["Shopping & Goods", "Services", "Public Amenities"],
        default=["Shopping & Goods", "Services", "Public Amenities"],
    )

    selected_prices = st.multiselect(
        "💰 Price Tier",
        ["Free", "Budget", "Mid-Range", "Premium"],
        default=["Free", "Budget", "Mid-Range", "Premium"],
    )

    mpesa_only = st.toggle("📱 M-Pesa Accepted Only", value=False)
    basemap_name = st.radio("🗺️ Map Style", list(BASEMAPS.keys()), index=1)

    st.divider()
    m_col1, m_col2 = st.columns(2)
    m_col1.metric("Spots", len(st.session_state.spots))
    m_col2.metric("Errands", len(st.session_state.errand_list))

# Apply Filters
filtered = [
    s
    for s in st.session_state.spots
    if s["category"] in selected_cats
    and s.get("price_tier", "Budget") in selected_prices
    and (not mpesa_only or "M-Pesa" in s.get("payment", []))
]
if search_query:
    q = search_query.lower()
    filtered = [
        s
        for s in filtered
        if q in s["name"].lower()
        or q in s["subcategory"].lower()
        or q in s["description"].lower()
        or any(q in n.lower() for n in s.get("notes", []))
    ]

# ==============================================================================
# 🚀 HERO BANNER
# ==============================================================================
st.markdown(
    """
    <div class="hero-card">
        <div class="hero-pill">KEYLESS OPEN-SOURCE GEO-WEB APP</div>
        <h1>🧭 MtaaGuide</h1>
        <p>Find shops, trusted services, M-Pesa spots, transit access & real-time local tips across town.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Matching Spots", len(filtered))
c2.metric("M-Pesa Ready", sum(1 for s in filtered if "M-Pesa" in s.get("payment", [])))
c3.metric("Total Local Tips", sum(len(s.get("notes", [])) for s in filtered))
c4.metric("Community Upvotes", sum(s.get("upvotes", 0) for s in filtered))

st.write("")

# ==============================================================================
# 📑 MAIN TABS
# ==============================================================================
tab_map, tab_dir, tab_errand, tab_add = st.tabs(
    ["🗺️ Explore Map", "📋 Smart Directory", "🧺 Errand Planner", "➕ Pin New Spot"]
)

with tab_map:
    if filtered:
        clat = sum(s["lat"] for s in filtered) / len(filtered)
        clon = sum(s["lon"] for s in filtered) / len(filtered)
    else:
        clat, clon = -1.2650, 36.8060

    tiles, attr = BASEMAPS[basemap_name]
    m = folium.Map(location=[clat, clon], zoom_start=15, tiles=tiles, attr=attr)

    for s in filtered:
        pay_str = ", ".join(s.get("payment", ["Cash"]))
        latest_note = s.get("notes", ["No tips yet"])[-1]
        popup_html = f"""
        <div style="font-family: 'Plus Jakarta Sans', sans-serif; min-width: 220px;">
            <strong style="color: #059669; font-size: 14px;">{s['name']}</strong><br>
            <span style="font-size: 11px; color: #475569;"><b>{s['category']}</b> • {s['subcategory']}</span><br>
            <p style="font-size: 12px; margin: 6px 0;">{s['description']}</p>
            <div style="font-size: 11px; color: #0F172A; line-height: 1.5;">
                <b>Hours:</b> {s['hours']}<br>
                <b>Price:</b> {s.get('price_tier', 'Budget')} | <b>Pay:</b> {pay_str}<br>
                <b>Access:</b> {s.get('transit', 'Walkable')}<br>
                <b>Latest Tip:</b> <i>"{latest_note}"</i>
            </div>
        </div>
        """
        folium.Marker(
            location=[s["lat"], s["lon"]],
            popup=folium.Popup(popup_html, max_width=270),
            tooltip=f"{s['name']} (👍 {s.get('upvotes', 0)})",
            icon=folium.Icon(
                color=CATEGORY_COLORS.get(s["category"], "cadetblue"),
                icon="info-sign",
            ),
        ).add_to(m)

    st_folium(m, width="stretch", height=530, returned_objects=[])

with tab_dir:
    top_left, top_right = st.columns([3, 1])
    with top_left:
        st.markdown(f"### {len(filtered)} Verified Local Spots")
    with top_right:
        if filtered:
            csv = pd.DataFrame(filtered).to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Export CSV",
                data=csv,
                file_name="mtaaguide_spots.csv",
                mime="text/csv",
                width="stretch",
            )

    if not filtered:
        st.info("No spots match your filters. Try adjusting the sidebar.")
    else:
        for s in sorted(filtered, key=lambda x: x.get("upvotes", 0), reverse=True):
            pay_badges = "".join(
                f'<span class="badge badge-pay">{p}</span>' for p in s.get("payment", [])
            )
            st.markdown(
                f"""
                <div class="spot-card">
                    <span class="badge badge-cat">{s['category']}</span>
                    <span class="badge badge-cat">{s['subcategory']}</span>
                    <span class="badge badge-price">{s.get('price_tier', 'Budget')}</span>
                    {pay_badges}
                    <span class="badge badge-transit">🚌 {s.get('transit', 'Walkable')}</span>
                    <div class="spot-title">{s['name']}</div>
                    <div class="spot-desc">{s['description']}</div>
                    <div class="spot-meta"><b>Hours:</b> {s['hours']}  |  <b>👍 {s.get('upvotes', 0)} upvotes</b>  |  <b>Coords:</b> {s['lat']:.5f}, {s['lon']:.5f}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            col_a, col_b, col_c = st.columns([1, 1.2, 3])
            with col_a:
                if st.button("👍 Upvote", key=f"up_{s['id']}", width="stretch"):
                    s["upvotes"] = s.get("upvotes", 0) + 1
                    save_spots(st.session_state.spots)
                    st.rerun()
            with col_b:
                in_list = s["id"] in st.session_state.errand_list
                label = "✅ In Errand List" if in_list else "🧺 Add to Errand"
                if st.button(label, key=f"err_{s['id']}", width="stretch"):
                    if in_list:
                        st.session_state.errand_list.remove(s["id"])
                    else:
                        st.session_state.errand_list.append(s["id"])
                    st.rerun()
            with col_c:
                with st.expander(f"💬 Local Tips ({len(s.get('notes', []))})"):
                    for note in s.get("notes", []):
                        st.write(f"• {note}")
                    new_note = st.text_input(
                        "Add a quick live tip:",
                        key=f"note_{s['id']}",
                        placeholder="e.g., Open now, short queue",
                    )
                    if st.button("Post Tip", key=f"post_{s['id']}") and new_note.strip():
                        s.setdefault("notes", []).append(new_note.strip())
                        save_spots(st.session_state.spots)
                        st.rerun()

with tab_errand:
    st.markdown("### 🧺 Smart Errand Route Planner")
    st.markdown("Pick spots from the **Smart Directory** to plan a single efficient town run.")

    selected_spots = [
        s for s in st.session_state.spots if s["id"] in st.session_state.errand_list
    ]
    if not selected_spots:
        st.info("Your errand list is empty. Click **Add to Errand** on any spot in the Smart Directory tab.")
    else:
        total_dist = 0.0
        route_coords = [(s["lat"], s["lon"]) for s in selected_spots]
        for i in range(len(route_coords) - 1):
            total_dist += haversine_km(*route_coords[i], *route_coords[i + 1])

        st.success(
            f"**{len(selected_spots)} stops** selected — Estimated straight-line route distance: **{total_dist:.2f} km**"
        )

        for idx, s in enumerate(selected_spots, start=1):
            r_col1, r_col2 = st.columns([5, 1])
            with r_col1:
                st.markdown(f"**Stop {idx}: {s['name']}** — *{s['subcategory']}* ({s['hours']})")
            with r_col2:
                if st.button("Remove", key=f"rem_{s['id']}", width="stretch"):
                    st.session_state.errand_list.remove(s["id"])
                    st.rerun()

        rm = folium.Map(location=route_coords[0], zoom_start=15, tiles="CartoDB positron")
        for idx, s in enumerate(selected_spots, start=1):
            folium.Marker(
                [s["lat"], s["lon"]],
                tooltip=f"Stop {idx}: {s['name']}",
                icon=folium.Icon(color="green", icon="ok-sign"),
            ).add_to(rm)
        if len(route_coords) >= 2:
            folium.PolyLine(route_coords, color="#059669", weight=4, opacity=0.85).add_to(rm)
        st_folium(rm, width="stretch", height=400, returned_objects=[])

        if st.button("🗑️ Clear Errand List"):
            st.session_state.errand_list = []
            st.rerun()

with tab_add:
    st.markdown("### ➕ Pin a New Spot (Click-on-Map Supported)")
    st.markdown("Click anywhere on the map below to capture coordinates, then fill in the details.")

    pick_map = folium.Map(location=[-1.2650, 36.8060], zoom_start=15, tiles="OpenStreetMap")
    pick_map.add_child(folium.LatLngPopup())
    map_out = st_folium(pick_map, width="stretch", height=340, key="picker_map")

    clicked_lat = -1.2650
    clicked_lon = 36.8060
    if map_out and map_out.get("last_clicked"):
        clicked_lat = map_out["last_clicked"]["lat"]
        clicked_lon = map_out["last_clicked"]["lng"]
        st.caption(f"📍 Captured coordinates: **{clicked_lat:.6f}, {clicked_lon:.6f}**")

    with st.form("add_spot_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Spot Name*", placeholder="e.g., Highlands Hardware")
            category = st.selectbox("Category*", ["Shopping & Goods", "Services", "Public Amenities"])
            subcategory = st.text_input("Subcategory*", placeholder="e.g., Hardware, ATM, Salon")
            price_tier = st.selectbox("Price Tier", ["Free", "Budget", "Mid-Range", "Premium"])
        with col2:
            hours = st.text_input("Opening Hours", value="8:00 AM – 6:30 PM")
            payment = st.multiselect("Payment Options", ["M-Pesa", "Cash", "Card", "Free"], default=["M-Pesa", "Cash"])
            transit = st.text_input("Transit / Access", value="Boda-Friendly")
            lat = st.number_input("Latitude*", value=float(clicked_lat), format="%.6f")
            lon = st.number_input("Longitude*", value=float(clicked_lon), format="%.6f")

        description = st.text_area("What can people buy or find here?*")
        first_tip = st.text_input("First Local Tip (Optional)", placeholder="e.g., Cheapest prices on Tuesdays")

        if st.form_submit_button("Publish Spot to MtaaGuide"):
            if not name.strip() or not subcategory.strip() or not description.strip():
                st.error("Please fill in Spot Name, Subcategory, and Description.")
            else:
                new_id = max((s["id"] for s in st.session_state.spots), default=0) + 1
                new_spot = {
                    "id": new_id,
                    "name": name.strip(),
                    "category": category,
                    "subcategory": subcategory.strip(),
                    "lat": float(lat),
                    "lon": float(lon),
                    "hours": hours.strip() or "Not specified",
                    "price_tier": price_tier,
                    "payment": payment or ["Cash"],
                    "transit": transit.strip() or "Walkable",
                    "description": description.strip(),
                    "upvotes": 1,
                    "notes": [first_tip.strip()] if first_tip.strip() else [],
                }
                st.session_state.spots.append(new_spot)
                save_spots(st.session_state.spots)
                st.success(f"**{name}** is now live on MtaaGuide!")
                st.rerun()
