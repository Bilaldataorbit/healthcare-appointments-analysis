"""Healthcare appointments: no-show dashboard.

Yeh dashboard sirf summary tables (outputs/tables/*.csv) parhta hai.
Mareezon ka asal (row-level) data is repo mein nahi hai.
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

TABLES = Path(__file__).resolve().parent.parent / "outputs" / "tables"
BLUE, RED, GREY = "#3b7ea1", "#c0392b", "#9fb8c8"

st.set_page_config(page_title="Medical Appointment No-Shows", page_icon="🏥", layout="wide")


@st.cache_data
def load(name: str) -> pd.DataFrame:
    return pd.read_csv(TABLES / f"{name}.csv")


# ---------- kya tables maujood hain? ----------
if not (TABLES / "kpi_summary.csv").exists():
    st.title("Medical Appointment No-Shows")
    st.info("Tables abhi nahi bani. Pehle notebooks 01 se 04 chalayein, phir dashboard dobara kholein.")
    st.stop()

kpi = dict(load("kpi_summary").values)
overall = kpi["Overall no-show rate (%)"]


def rate_bar(t: pd.DataFrame, x: str, title: str) -> go.Figure:
    """No-show rate ka bar chart, 95% confidence range ke saath."""
    fig = go.Figure(go.Bar(
        x=t[x].astype(str), y=t["no_show_rate"], marker_color=BLUE,
        error_y=dict(type="data", symmetric=False,
                     array=t["ci_high"] - t["no_show_rate"], arrayminus=t["no_show_rate"] - t["ci_low"]),
        customdata=t["appointments"],
        hovertemplate="%{x}<br>No-show: %{y:.1f}%<br>Appointments: %{customdata:,}<extra></extra>"))
    fig.add_hline(y=overall, line_dash="dash", line_color=RED,
                  annotation_text=f"overall {overall:.1f}%", annotation_position="top left")
    fig.update_layout(title=title, yaxis_title="No-show rate (%)", height=420, margin=dict(t=60, b=20))
    return fig


# ---------- header ----------
st.title("🏥 Medical appointment no-shows")
st.caption(
    "Data: Kaggle 'Medical Appointment No Shows' (CC BY-NC-SA 4.0), Brazil, appointments 29 Apr - 8 Jun 2016. "
    "No-show = mareez appointment par nahi aaya. Yeh dashboard sirf associations dikhata hai, wajah nahi."
)

tab_over, tab_pat, tab_fac, tab_rec, tab_data = st.tabs(
    ["Overview", "Patterns", "Factors", "Recommendations", "Data & cleaning"])

# ---------- Overview ----------
with tab_over:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Appointments", f"{kpi['Appointments']:,.0f}")
    c2.metric("Patients", f"{kpi['Unique patients']:,.0f}")
    c3.metric("No-show rate", f"{overall:.1f}%")
    c4.metric("Same-day share", f"{kpi['Same-day appointments (% of all)']:.1f}%")

    st.subheader("No-shows kahan se aate hain?")
    share = load("lead_group_share")
    fig = go.Figure()
    fig.add_bar(x=share["lead_group"], y=share["pct_of_appointments"], name="Appointments ka hissa", marker_color=GREY)
    fig.add_bar(x=share["lead_group"], y=share["pct_of_no_shows"], name="No-shows ka hissa", marker_color=RED)
    fig.update_layout(barmode="group", yaxis_title="%", xaxis_title="Booking se appointment tak ka intezaar",
                      height=400, margin=dict(t=20, b=20))
    st.plotly_chart(fig, width="stretch")
    st.success(
        f"8+ din pehle book hui appointments kul ka {kpi['Appointments booked 8+ days ahead (% of all)']:.1f}% hain, "
        f"un mein no-show {kpi['No-show rate, booked 8+ days ahead (%)']:.1f}% hai, aur woh saare no-shows ka "
        f"{kpi['Share of all no-shows from 8+ day bookings (%)']:.1f}% banati hain. "
        f"Usi din ki appointments mein no-show sirf {kpi['No-show rate, same day (%)']:.1f}% hai."
    )

# ---------- Patterns ----------
with tab_pat:
    choice = st.radio("Dekhein", ["Intezaar (lead time)", "Age group", "Weekday", "Gender", "Neighbourhood"],
                      horizontal=True)
    if choice == "Intezaar (lead time)":
        st.plotly_chart(rate_bar(load("no_show_by_lead_group"), "lead_group", "No-show rate by waiting time"),
                        width="stretch")
        st.caption("Jitna zyada intezaar, utna zyada no-show.")
    elif choice == "Age group":
        st.plotly_chart(rate_bar(load("no_show_by_age_group"), "age_group", "No-show rate by age group"),
                        width="stretch")
        st.caption("5-34 saal mein zyada, 50+ mein kam.")
    elif choice == "Weekday":
        st.plotly_chart(rate_bar(load("no_show_by_weekday"), "appointment_weekday", "No-show rate by weekday"),
                        width="stretch")
        st.warning("Saturday par sirf 39 appointments hain, is liye us ka rate qabil-e-bharosa nahi (lamba error bar).")
    elif choice == "Gender":
        st.plotly_chart(rate_bar(load("no_show_by_gender"), "gender", "No-show rate by gender"),
                        width="stretch")
        st.caption("Farq bohat chhota hai.")
    else:
        nb = load("no_show_by_neighbourhood")
        min_n = st.slider("Kam az kam appointments per neighbourhood", 100, 3000, 1000, step=100)
        sel = nb[nb["appointments"] >= min_n].sort_values("no_show_rate")
        sel = sel.assign(neighbourhood=sel["neighbourhood"].str.title())
        st.write(f"{len(sel)} neighbourhoods dikh rahi hain (kul {len(nb)}).")
        if len(sel):
            fig = rate_bar(sel, "neighbourhood", "No-show rate by neighbourhood")
            fig.update_layout(xaxis_tickangle=-60, height=520)
            st.plotly_chart(fig, width="stretch")
        st.caption("Chhote neighbourhoods ka rate ghair-mustaqil hota hai, is liye slider se unhein filter kiya jata hai.")

    st.divider()
    st.subheader("Age x intezaar")
    heat = load("risk_heatmap")
    piv = heat.pivot(index="age_group", columns="lead_group", values="no_show_rate")
    piv = piv.loc[["0-4", "5-17", "18-34", "35-49", "50-64", "65+"],
                  ["Same day", "1-3 days", "4-7 days", "8-14 days", "15-30 days", "31+ days"]]
    fig = px.imshow(piv, text_auto=".0f", color_continuous_scale="Reds", aspect="auto",
                    labels=dict(color="No-show %", x="Intezaar", y="Age group"))
    fig.update_layout(height=420, margin=dict(t=20))
    st.plotly_chart(fig, width="stretch")

    st.subheader("Roz ki appointments")
    daily = load("daily_appointments")
    fig = px.line(daily, x="appointment_date", y="appointments", markers=True)
    fig.update_layout(height=320, margin=dict(t=20), xaxis_title=None)
    st.plotly_chart(fig, width="stretch")
    st.caption("Neeche wala point ek Saturday hai (39 appointments). Data sirf ~6 hafton ka hai.")

# ---------- Factors ----------
with tab_fac:
    st.subheader("Seedhe (raw) farq")
    flags = load("no_show_by_flags")
    flags["has_it"] = flags["has_it"].map({0: "Nahi", 1: "Haan"})
    fig = px.bar(flags, x="factor", y="no_show_rate", color="has_it", barmode="group",
                 color_discrete_map={"Nahi": GREY, "Haan": BLUE},
                 labels={"no_show_rate": "No-show rate (%)", "factor": "", "has_it": ""})
    fig.add_hline(y=overall, line_dash="dash", line_color=RED)
    fig.update_layout(height=400, margin=dict(t=20))
    st.plotly_chart(fig, width="stretch")
    st.caption("Raw farq dhoka de sakte hain: maslan hypertension wale zyada umar ke hote hain, aur umar-raseeda log kam no-show karte hain.")

    st.subheader("SMS ka paradox")
    st.write(
        "Raw mein SMS wale zyada no-show karte hain (27.6% vs 16.7%). Wajah: jin appointments par SMS gaya un mein "
        "koi bhi usi din ki nahi thi, aur usi din ki appointments mein no-show waise hi kam hota hai. "
        "Barabar intezaar ke andar dekhein to nateeja ulta hai:")
    sms = load("sms_by_lead_group")
    fig = go.Figure()
    fig.add_bar(x=sms["lead_group"], y=sms["no_show_rate_no_sms"], name="SMS nahi gaya", marker_color=GREY)
    fig.add_bar(x=sms["lead_group"], y=sms["no_show_rate_sms"], name="SMS gaya", marker_color=BLUE)
    fig.update_layout(barmode="group", yaxis_title="No-show rate (%)", height=400, margin=dict(t=20))
    st.plotly_chart(fig, width="stretch")
    st.info("SMS clinic ne khud chuna tha (tajarba nahi), is liye yeh sabit nahi karta ke SMS ne asar kiya.")

    st.subheader("Sab factors ek saath (adjusted odds ratio)")
    orr = load("odds_ratios")
    orr = orr[~orr["factor"].str.startswith("Intezaar")].iloc[::-1]
    fig = go.Figure(go.Scatter(
        x=orr["odds_ratio"], y=orr["factor"], mode="markers", marker=dict(color=BLUE, size=10),
        error_x=dict(type="data", symmetric=False, array=orr["ci_high"] - orr["odds_ratio"],
                     arrayminus=orr["odds_ratio"] - orr["ci_low"])))
    fig.add_vline(x=1, line_dash="dash", line_color=RED)
    fig.update_layout(xaxis_title="Odds ratio (1 = koi asar nahi)", height=380, margin=dict(t=20))
    st.plotly_chart(fig, width="stretch")
    st.caption("1 se bara = no-show ke odds zyada, 1 se chhota = kam. Intezaar ke groups alag hain "
               "(usi din ke muqable mein 1-3 din par odds taqreeban 6.8 guna, 31+ din par 12.8 guna). "
               "Gender aur handicap ka asar 1 se alag sabit nahi hota.")
    with st.expander("Poori odds ratio table"):
        st.dataframe(load("odds_ratios").round(3), width="stretch", hide_index=True)

# ---------- Recommendations ----------
with tab_rec:
    st.subheader("Data se nikli sifarishein (aazmaane layak, sabit nahi)")
    st.markdown(
        f"""
1. **8+ din pehle book hui appointments par reminder/follow-up lagayein.** Yeh {kpi['Appointments booked 8+ days ahead (% of all)']:.1f}% appointments hain par {kpi['Share of all no-shows from 8+ day bookings (%)']:.1f}% no-shows.
2. **4+ din pehle book hui, bina SMS wali {kpi['Booked 4+ days ahead, no SMS: appointments']:,.0f} appointments par reminder ka chhota tajarba (pilot) karein.** Un mein no-show {kpi['Booked 4+ days ahead, no SMS: no-show rate (%)']:.1f}% hai, SMS wali mein {kpi['Booked 4+ days ahead, SMS sent: no-show rate (%)']:.1f}%.
3. **5-34 saal ke mareezon ko lambe intezaar par khaas yaad-dehani.** Heatmap mein wahan 36-41% no-show hai.
4. **Jahan mumkin ho, jaldi ka slot offer karein.** Usi din 4.6% no-show hai, lekin yeh wo log hain jo pehle se aana chahte thay, is liye asar ka dawa na karein.
5. **Gender ya weekday par resources na lagayein.** Farq chhota ya sabit nahi.
"""
    )
    st.info("Sirf randomised tajarba (maslan nisf mareezon ko random SMS) sabit kar sakta hai ke SMS ne asar kiya.")
    st.subheader("Hadood")
    st.markdown(
        "- Data sirf ~6 hafton ka hai, ek hi system, Brazil.\n"
        "- Taqreeban 66% appointments aise mareezon ki hain jo kai baar aaye, rows aapas mein independent nahi.\n"
        "- Mareez ke na aane ki asal wajah (doori, transport, bimari) data mein nahi.\n"
        "- Yeh associations hain, wajah nahi."
    )

# ---------- Data & cleaning ----------
with tab_data:
    st.subheader("Cleaning log")
    st.write("Raw data se 11 rows hataye gaye (110,527 se 110,516). Har qadam yahan likha hai:")
    st.dataframe(load("cleaning_log"), width="stretch", hide_index=True)
    st.caption("Source: Kaggle 'Medical Appointment No Shows', CC BY-NC-SA 4.0. Is repo mein raw data nahi, sirf summary tables hain.")
