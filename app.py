import os
from html import escape
import json
from urllib.parse import quote

import pandas as pd
import plotly.graph_objects as go
import psycopg
import streamlit as st
from theme_switch import theme_switch
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Namma Market",
    page_icon="🥬",
    layout="wide",
)

# CABBAGE THEME SWITCH
if "theme_dark" not in st.session_state:
    st.session_state.theme_dark = False

theme = st.session_state.theme_dark

if theme:
    bg = "#141817"
    card_bg = "#202725"
    text_color = "#F2F5F2"
    secondary = "#A4B0A8"
    border_color = "#343E38"
    accent_color = "#78A889"
    input_bg = "#29332D"
    grid_color = "rgba(164,176,168,0.12)"
else:
    bg = "#FFFFFF"
    card_bg = "#F2F6F2"
    text_color = "#0F0F0F"
    secondary = "#7AB490"
    border_color = "#2E492E"
    accent_color = "#347A50"
    input_bg = "#F2F6F2"
    grid_color = "rgba(37,67,55,0.10)"

# TOP HEADER STYLE (matches active light/dark theme)
st.markdown(
    f"""
<style>
header[data-testid="stHeader"] {{
    background-color: {bg} !important;
    border-bottom: 1px solid {border_color};
}}
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    f"""
<style>
:root {{
    --mp-accent: {accent_color};
}}

[data-testid="stAppViewContainer"],
[data-testid="stAppViewContainer"] > .main,
section.main {{
    background-color: transparent !important;
}}

.stApp {{
    background-color: {bg};
    background-image:
        linear-gradient({grid_color} 1px, transparent 1px),
        linear-gradient(90deg, {grid_color} 1px, transparent 1px);
    background-size: 32px 32px;
}}

.block-container {{
    padding-top: 2.5rem;
    max-width: 1200px;
}}

/* Right-align the single theme toggle */
div[data-testid="stCheckbox"] {{
    display: flex;
    justify-content: flex-end;
}}

.hero {{
    position: relative;
    border-radius: 20px;
    padding: 30px;
    padding-right: 112px;
    box-shadow: 0 4px 18px rgba(0,0,0,0.04);
}}

.hero h1 {{
    margin: 0 !important;
    color: {text_color};
    font-size: 44px;
    line-height: 1;
}}

.hero p {{
    margin: 0 0 0 0 !important;
    color: {secondary};
}}

/* Lock theme_switch iframe to top-right of the hero */
div[data-testid="stElementContainer"]:has(iframe[title*="theme_switch"]),
div[data-testid="stIFrame"]:has(iframe[title*="theme_switch"]),
div[data-testid="stElementContainer"]:has(iframe[srcdoc*="Toggle dark mode"]),
div[data-testid="stIFrame"]:has(iframe[srcdoc*="Toggle dark mode"]) {{
    position: absolute !important;
    top: calc(2.5rem + 28px) !important;
    right: 28px !important;
    width: 86px !important;
    z-index: 50 !important;
}}

.stApp h3,
.stApp h4,
.stApp p,
.stApp label,
.stApp li,
.stApp [data-testid="stMarkdownContainer"] {{
    color: {text_color};
}}

div[data-testid="stVerticalBlockBorderWrapper"] {{
    background-color: {card_bg} !important;
    border-color: {border_color} !important;
    border-radius: 16px !important;
}}

.card {{
    background: {card_bg};
    border: 1px solid {border_color};
    border-radius: 14px;
    padding: 12px 14px;
    height: 145px;
    width: 100%;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: center;
    margin-bottom: 8px;
}}

.card small {{
    color: {secondary};
}}

.card b {{
    font-size: 28px;
    color: {text_color};
    margin: 6px 0;
    font-weight: 700;
}}

.card span {{
    color: {accent_color};
    font-size: 13px;
    font-weight: 600;
}}

div[data-testid="stAlert"] {{
    background: {card_bg} !important;
    color: {text_color} !important;
    border: 1px solid {border_color} !important;
    border-radius: 12px !important;
}}

div[data-testid="stAlert"] > div,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] {{
    background: {card_bg} !important;
    color: {text_color} !important;
    border-radius: 12px !important;
}}

@media (max-width: 640px) {{
    .block-container {{
        padding-top: 4.5rem;
        padding-left: 0.65rem;
        padding-right: 0.65rem;
    }}
    .hero {{
        padding: 14px 16px;
        padding-right: 92px;
        border-radius: 16px;
    }}
    .hero h1 {{
        font-size: 22px;
        line-height: 1.2;
    }}
    div[data-testid="stElementContainer"]:has(iframe[title*="theme_switch"]),
    div[data-testid="stIFrame"]:has(iframe[title*="theme_switch"]),
    div[data-testid="stElementContainer"]:has(iframe[srcdoc*="Toggle dark mode"]),
    div[data-testid="stIFrame"]:has(iframe[srcdoc*="Toggle dark mode"]) {{
        top: calc(1rem + 14px) !important;
        right: 12px !important;
        width: 80px !important;
    }}
    .card {{
        height: auto !important;
        min-height: 96px;
        padding: 10px 12px;
    }}
    .card b {{
        font-size: 22px;
    }}
    div[data-testid="stTabs"] {{
        margin-top: 16px !important;
    }}
    div[data-testid="stTabs"] [role="tablist"] {{
        display: flex !important;
        flex-wrap: nowrap !important;
        overflow-x: auto !important;
        overflow-y: hidden !important;
        -webkit-overflow-scrolling: touch !important;
        scroll-snap-type: x proximity;
        scrollbar-width: none;
        gap: 8px !important;
        padding: 4px 2px 8px 2px !important;
        justify-content: flex-start !important;
    }}
    div[data-testid="stTabs"] [role="tablist"]::-webkit-scrollbar {{
        display: none;
    }}
    div[data-testid="stTab"] {{
        flex: 0 0 auto !important;
        scroll-snap-align: start;
        padding: 6px 12px !important;
        border-radius: 10px !important;
    }}
    div[data-testid="stTab"] p,
    [role="tab"] p {{
        font-size: 14px !important;
        white-space: nowrap !important;
        margin: 0 !important;
    }}
}}

div.stTabs [data-testid="stTabHighlight"],
div.stTabs [data-baseweb="tab-highlight"],
div.stTabs [class*="highlight"] {{
    display: none !important;
}}

div[data-testid="stTab"] p,
div[data-testid="stTab"] [data-testid="stMarkdownContainer"],
[role="tab"] p {{
    font-size: 18px !important;
    font-weight: 600 !important;
}}

div.stTabs [role="tab"][aria-selected="true"],
button[role="tab"][aria-selected="true"] {{
    background: transparent !important;
    box-shadow: none !important;
}}

[data-testid="stMultiSelect"] [data-tag] {{
    background: {accent_color} !important;
    color: #FFFFFF !important;
}}

[data-testid="stMultiSelect"] [data-tag] * {{
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
}}

div.stTabs [role="tablist"] [data-baseweb="tab-highlight"]::after,
div.stTabs [role="tab"][aria-selected="true"]::after,
div[data-testid="stTabs"] [role="tab"][aria-selected="true"]::before {{
    display: none !important;
    background: transparent !important;
    content: none !important;
}}

.react-aria-SelectionIndicator,
div[data-testid="stTab"] .react-aria-SelectionIndicator {{
    background: {accent_color} !important;
    background-color: {accent_color} !important;
    border-color: {accent_color} !important;
}}

div[data-testid="stTabs"] {{
    margin-top: 32px !important;
}}

div[data-testid="stTabs"] [role="tablist"] {{
    display: flex !important;
    width: 100% !important;
    gap: 0 !important;
}}

div[data-testid="stTab"] {{
    flex: 1 1 0 !important;
    justify-content: center !important;
    text-align: center !important;
}}
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data(ttl=3600)
def read(sql, params=None):
    with psycopg.connect(os.environ["NEON_URL"]) as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        return pd.DataFrame(cur.fetchall(), columns=[c.name for c in cur.description])


def pick(box, label, values, favourite, show=str):
    values = list(values)
    return box.selectbox(
        label,
        values,
        format_func=show,
        index=values.index(favourite) if favourite in values else 0,
    )


LANG = {
    "Tamil Nadu": "ta",
    "Kerala": "ml",
    "Karnataka": "kn",
    "Andhra Pradesh": "te",
    "Telangana": "te",
}


@st.cache_data
def load_names():
    if not os.path.exists("translations.json"):
        return {}
    with open("translations.json", encoding="utf-8") as f:
        return json.load(f)


def bilingual(name):
    local = load_names().get(name, {}).get(LANG.get(state), "")
    return f"{name} - {local}" if local else name


def card(box, label, value, note):
    box.markdown(
        f'<div class="card" title="{escape(note)}">'
        f"<small>{label}</small>"
        f"<b>{value}</b>"
        f"<span>{escape(note)}</span>"
        f"</div>",
        unsafe_allow_html=True,
    )


def draw(fig, height=380):
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=text_color),
        dragmode=False,  # disables drag/pan
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor=grid_color,
        zeroline=False,
        tickfont=dict(color=text_color),
        title_font=dict(color=text_color),
        fixedrange=True,  # locks X axis zoom/pan
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=grid_color,
        zeroline=False,
        tickfont=dict(color=text_color),
        title_font=dict(color=text_color),
        fixedrange=True,  # locks Y axis zoom/pan
    )
    st.plotly_chart(fig, config={"displayModeBar": False, "scrollZoom": False, "staticPlot": True}, use_container_width=True)


st.markdown(
    """
<div class="hero">
  <h1>🥬 Latest Vegetable Market</h1>
  <p>🏷️ Check the price before you buy</p>
</div>
""",
    unsafe_allow_html=True,
)

new_value = theme_switch(
    value=st.session_state.theme_dark,
    key="hero_theme_switch",
)
if new_value is not None and new_value != st.session_state.theme_dark:
    st.session_state.theme_dark = new_value
    st.rerun()

with st.container(border=True):
    st.markdown("### 🧺 What do you want to check?")
    a, b = st.columns(2)
    states = read("SELECT DISTINCT state FROM markets ORDER BY state")
    state = pick(a, "📍 Where do you live?", states["state"], "Tamil Nadu")
    items = read("SELECT DISTINCT commodity FROM price_report WHERE state=%s ORDER BY 1", (state,))
    item = pick(b, "🏷️ Which item? (tap and type to search)", items["commodity"], "Tomato", bilingual)

df = read(
    "SELECT full_date,district,market,modal_price FROM price_report "
    "WHERE state=%s AND commodity=%s",
    (state, item),
)
df["price"] = df["modal_price"].astype(float) / 100
latest = df.full_date.max()
m = (
    df[df.full_date == latest]
    .groupby(["market", "district"], as_index=False)
    .price.median()
    .sort_values("price")
)
typical = m.price.median()
trend = df.groupby("full_date").price.median()

basket = read(
    "SELECT commodity, full_date, percentile_cont(0.5) WITHIN GROUP "
    "(ORDER BY modal_price) AS price FROM price_report "
    "WHERE state=%s GROUP BY commodity, full_date",
    (state,),
)
basket["price"] = basket["price"].astype(float) / 100
dates = sorted(basket.full_date.unique())
today = basket[basket.full_date == dates[-1]].set_index("commodity").price

st.markdown(
    f"<h2 style='margin-bottom:0px; padding-bottom:0px;'>{bilingual(item)}</h2>",
    unsafe_allow_html=True,
)

if len(trend) >= 3:
    avg_7d = trend.tail(7).mean()
    if avg_7d > 0:
        diff_pct = ((typical - avg_7d) / avg_7d) * 100

        if diff_pct >= 25:
            label, msg, accent = "Price spike : ", f"{diff_pct:.0f}% above the recent average (₹{avg_7d:.0f}/kg).", "#F87171"
        elif diff_pct >= 10:
            label, msg, accent = "A bit high : ", f"{diff_pct:.0f}% above the recent average (₹{avg_7d:.0f}/kg).", "#FBBF24"
        elif diff_pct <= -10:
            label, msg, accent = "Good deal : ", f"{abs(diff_pct):.0f}% below the recent average (₹{avg_7d:.0f}/kg).", "#4ADE80"
        else:
            label, msg, accent = "Normal price : ", f"Around the recent average (₹{avg_7d:.0f}/kg).", "#94A3B8"

        st.markdown(
            f'<div style="font-size:0.9rem;margin:6px 0 12px 0;line-height:1.45;word-break:break-word;">'
            f'<span style="color:{accent_color};font-weight:600;">Showing {escape(item)} in {escape(state)} · {latest:%d %b %Y}</span>'
            f'<span style="color:{secondary};margin:0 8px;">|</span>'
            f'<span style="color:{text_color};font-weight:600;">{escape(label)}</span>'
            f'<span style="color:{accent_color};font-weight:600;">{escape(msg)}</span>'
            f"</div>",
            unsafe_allow_html=True,
        )

age_days = (pd.Timestamp.today().normalize() - pd.to_datetime(latest)).days
if age_days >= 2:
    st.warning(f"⚠️ Latest data is from {age_days} days ago ({latest:%d %b %Y}). Market prices today may be slightly different.")

st.markdown("<div style='height:25px'></div>", unsafe_allow_html=True)

cols = st.columns(4)

card(cols[0], "💰 Usual price for 1 kg", f"₹{typical:.0f}", f"Across {len(m)} markets")
labels = ["🥇 Cheapest market", "🥈 2nd cheapest", "🥉 3rd cheapest"]
for col, label, (_, row) in zip(cols[1:], labels, m.head(3).iterrows()):
    card(col, label, f"₹{row.price:.0f}", f"{row.market}, {row.district}")

t1, t2, t3, t4, t5 = st.tabs(
    [
        "🏠 Latest prices",
        "🛒 My shopping cost",
        "🏪 Is my shop costly?",
        "📈 Price up or down",
        "📍 Prices near me",
    ]
)

with t1:
    st.info("See which markets sell this item at the lowest price.")
    left, right = st.columns(2)

    with left:
        st.markdown("**10 cheapest markets (₹/kg)**")
        top = m.head(10)
        draw(
            go.Figure(
                go.Bar(
                    x=top.price,
                    y=top.market,
                    orientation="h",
                    text=top.price.round(),
                    marker=dict(color=top.price, colorscale="Tealgrn_r"),
                )
            ).update_yaxes(autorange="reversed"),
            height=340,
        )

    with right:
        st.markdown("**How the price changed day by day**")
        if len(trend) > 1:
            draw(
                go.Figure(
                    go.Scatter(
                        x=trend.index,
                        y=trend.values,
                        mode="lines+markers",
                        line=dict(color="#fbbf24", width=3),
                    )
                ),
                height=340,
            )
        else:
            st.caption("We need at least two days of prices.")

with t2:
    st.info("Pick your vegetables and edit the **Qty (kg)** column to add up your total.")
    default_items = [x for x in ["Tomato", "Onion", "Potato"] if x in today.index]
    chosen = st.multiselect("Choose vegetables", list(today.index), default_items, format_func=bilingual)

    left_col, right_col = st.columns([3, 2], gap="large")

    with left_col:
        if chosen:
            cart_df = pd.DataFrame(
                {
                    "Vegetable": [bilingual(x) for x in chosen],
                    "₹ / kg": [float(round(today[x])) for x in chosen],
                    "Qty (kg)": [1.0 for _ in chosen],
                }
            )
            edited = st.data_editor(
                cart_df,
                hide_index=True,
                use_container_width=True,
                disabled=["Vegetable", "₹ / kg"],
                column_config={
                    "Qty (kg)": st.column_config.NumberColumn(min_value=0.0, max_value=100.0, step=0.5),
                },
            )
            total = float((edited["₹ / kg"] * edited["Qty (kg)"]).sum())
        else:
            edited = pd.DataFrame(columns=["Vegetable", "₹ / kg", "Qty (kg)"])
            total = 0.0
            st.caption("No vegetables selected yet.")

    with right_col:
        with st.container(border=True):
            st.metric("Total cost at market price", f"₹{total:,.0f}")

            if chosen and total > 0:
                lines = [f"*{state} Market List ({latest:%d %b %Y})*"]
                for _, r in edited.iterrows():
                    if r["Qty (kg)"] > 0:
                        item_cost = r["₹ / kg"] * r["Qty (kg)"]
                        lines.append(f"- {r['Vegetable']} - {r['Qty (kg)']:g} kg (₹{item_cost:,.0f})")
                lines.append(f"Wholesale total: ₹{total:,.0f} (not a bill)")
                lines.append(f"*Keep about ₹{total * 1.2:,.0f} to ₹{total * 1.4:,.0f} for shop buying*")

                msg = "\n".join(lines)
                wa_url = f"https://api.whatsapp.com/send?text={quote(msg, safe='')}"

                wa_icon = (
                    '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" '
                    'viewBox="0 0 24 24" fill="#ffffff" style="vertical-align:middle;">'
                    '<path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38'
                    "c1.45.79 3.08 1.21 4.74 1.21 5.46 0 9.91-4.45 9.91-9.91 0-2.65-1.03-5.14-2.9-7.01A9.816 "
                    '9.816 0 0 0 12.04 2zm5.82 14.07c-.24.68-1.41 1.3-1.95 1.38-.5.07-1.13.1-1.82-.12'
                    "-.42-.13-.96-.31-1.65-.61-2.91-1.26-4.81-4.2-4.96-4.39-.14-.19-1.18-1.57-1.18-3"
                    "s.75-2.13 1.01-2.42c.27-.29.58-.36.77-.36h.56c.18 0 .42-.07.66.5.24.58.83 2.02.9 2.17"
                    ".07.14.12.31.02.5-.1.19-.14.31-.29.48-.14.17-.3.38-.43.51-.14.14-.29.3-.13.58.17.29"
                    ".75 1.23 1.6 1.99 1.1.98 2.02 1.28 2.31 1.43.29.14.46.12.63-.07.17-.19.72-.84.91-1.13"
                    '.19-.29.39-.24.65-.14.27.1 1.69.8 1.98.94.29.14.48.22.55.34.07.12.07.7-.17 1.38z"/>'
                    "</svg>"
                )

                st.markdown(
                    f'<a href="{wa_url}" target="_blank" rel="noopener noreferrer" style="'
                    "display:inline-flex;align-items:center;gap:8px;"
                    "background:#25D366;color:#ffffff;font-weight:600;font-size:15px;"
                    "padding:10px 18px;border-radius:10px;text-decoration:none;"
                    'margin:8px 0 12px 0;">'
                    f"{wa_icon}<span>Send to WhatsApp</span></a>",
                    unsafe_allow_html=True,
                )

                with st.expander("Preview / Copy text"):
                    st.code(msg, language=None)
            else:
                st.caption("Select items and set quantity above 0 kg to share.")

with t3:
    st.info(
        "**Why use this?** Your shop may charge much more than the big market. "
        "Type the shop price and see the difference.\n\n"
        "**How it helps:** you can decide to buy from this shop, try another one, "
        "or buy in bulk from a market."
    )
    shop = st.number_input(
        f"My shop's price for 1 kg of {item}",
        0.0,
        2000.0,
        float(round(typical)),
        1.0,
        key=f"shop_{state}_{item}",
    )
    extra = shop - typical
    fair_low, fair_high = typical * 1.2, typical * 1.4
    st.caption(
        f"Wholesale: ₹{typical:.0f}/kg · Rough retail guide: ₹{fair_low:.0f}–₹{fair_high:.0f}/kg (est. +20–40%)  |  "
        f"Data: {latest:%d %b %Y} · {len(m)} markets"
    )
    if shop <= typical:
        st.success("At or below wholesale — good deal (assuming fresh quality).")
    elif shop <= fair_high:
        st.info(f"Within the rough retail guide (₹{extra:.0f}/kg above wholesale).")
    else:
        st.warning(
            f"₹{shop - fair_high:.0f}/kg above the rough retail guide "
            f"(₹{extra:.0f}/kg above wholesale)."
        )

    with st.expander("🚕 Optional: side check for market travel"):
        fare = st.number_input("Round-trip auto/bus fare (₹)", 0.0, 1000.0, 0.0, 10.0, key=f"fare_{state}_{item}")
        qty_kg = st.number_input("Planned purchase (kg)", 0.5, 100.0, 3.0, 0.5, key=f"qty_{state}_{item}")
        gross_saved = max(extra, 0.0) * qty_kg
        net = gross_saved - fare
        st.caption(f"Est. gap vs. wholesale: ₹{gross_saved:.0f} · After fare: ₹{net:+.0f}")

with t4:
    st.info("See which items became costlier or cheaper since the previous report.")
    if len(dates) < 2:
        st.write("We need at least two days of prices.")
    else:
        two = read("SELECT commodity, district, market, full_date, modal_price "
                   "FROM price_report WHERE state=%s AND full_date IN (%s, %s)",
                   (state, dates[-2], dates[-1]))
        two["modal_price"] = two["modal_price"].astype(float) / 100
        pivot = two.pivot_table(index=["commodity", "district", "market"],
                                columns="full_date", values="modal_price",
                                aggfunc="median").dropna()
        change = (pivot[dates[-1]] - pivot[dates[-2]]).groupby("commodity").median().round(1)
        change.index = change.index.map(bilingual)
        up, down = st.columns(2)
        up.markdown("**🔺 Price went up**")
        up.dataframe(change[change > 0].nlargest(10).rename("₹ per kg"))
        down.markdown("**🔻 Price went down**")
        down.dataframe(change[change < 0].nsmallest(10).rename("₹ per kg"))
        st.caption(f"{dates[-2]:%d %b} compared with {dates[-1]:%d %b} · same markets only")

with t5:
    st.info("Choose your district to see prices in its markets.")
    district = st.selectbox("My district", sorted(m.district.unique()))
    st.dataframe(
        m[m.district == district][["market", "price"]].rename(
            columns={"market": "Market", "price": "₹ per kg"}
        ),
        hide_index=True,
    )

st.caption("📌 Source: data.gov.in (Govt. of India) · Wholesale prices")