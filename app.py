import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------
# Page Configuration & Global Styling
# ---------------------------------------------------------
st.set_page_config(
    page_title="Blinkit Grocery Sales Analytics",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

GREEN_PRIMARY = "#2E7D32"
GREEN_DARK = "#1B5E20"
GOLD_ACCENT = "#D97706"
YELLOW_BRAND = "#F7CB05"
NAVY_PRIMARY = "#1F4E79"
TEAL_ACCENT = "#0D9488"
SLATE_TEXT = "#0F172A"
MUTED_TEXT = "#475569"

st.markdown(
    """
    <style>
    .main .block-container {
        padding-top: 1.25rem;
        padding-bottom: 2rem;
        max-width: 1380px;
    }
    .hero-banner {
        background: linear-gradient(135deg, #FEF9C3 0%, #FFFFFF 55%, #ECFDF5 100%);
        border: 1px solid #E2E8F0;
        border-left: 6px solid #2E7D32;
        border-radius: 12px;
        padding: 1.1rem 1.35rem;
        margin-bottom: 1rem;
    }
    .hero-title {
        font-size: clamp(1.18rem, 2.2vw, 1.75rem);
        font-weight: 800;
        color: #0F172A;
        margin: 0 0 0.25rem 0;
        line-height: 1.22;
        overflow-wrap: anywhere;
    }
    .hero-sub {
        font-size: clamp(0.82rem, 1.1vw, 0.95rem);
        color: #475569;
        margin: 0;
        line-height: 1.4;
    }
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(195px, 1fr));
        gap: 0.75rem;
        margin-bottom: 0.9rem;
    }
    .kpi-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 0.9rem 1rem;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
    .kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #475569;
        margin-bottom: 0.22rem;
    }
    .kpi-value {
        font-size: clamp(1.30rem, 2.0vw, 1.75rem);
        font-weight: 800;
        color: #0F172A;
        line-height: 1.15;
        margin-bottom: 0.2rem;
        white-space: nowrap;
    }
    .kpi-sub {
        font-size: 0.76rem;
        color: #64748B;
        line-height: 1.3;
    }
    .insight-box {
        background-color: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-left: 4px solid #1F4E79;
        border-radius: 8px;
        padding: 0.85rem 1rem;
        font-size: 0.90rem;
        color: #1E293B;
        margin-top: 0.6rem;
        margin-bottom: 1rem;
        line-height: 1.45;
    }
    .section-hdr {
        font-size: clamp(0.98rem, 1.3vw, 1.08rem);
        font-weight: 700;
        color: #1F4E79;
        margin-top: 0.4rem;
        margin-bottom: 0.35rem;
    }
    div[data-baseweb="tab-list"] {
        overflow-x: auto;
        overflow-y: hidden;
        flex-wrap: nowrap;
        scrollbar-width: thin;
        -webkit-overflow-scrolling: touch;
    }
    div[data-baseweb="tab-list"] button {
        flex-shrink: 0;
        white-space: nowrap;
    }
    div[role="radiogroup"] {
        flex-wrap: wrap;
        gap: 0.35rem 0.75rem;
    }
    @media (max-width: 768px) {
        .main .block-container {
            padding-left: 0.85rem;
            padding-right: 0.85rem;
            padding-top: 0.85rem;
        }
        .hero-banner {
            padding: 0.9rem 1rem;
        }
        .kpi-card {
            padding: 0.75rem 0.85rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# Data Loading & Deterministic Cleaning
# ---------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "BlinkIT Grocery Data.xlsx")
SQL_PATH = os.path.join(BASE_DIR, "BlinkIt_SQL.sql")


@st.cache_data(show_spinner="Loading Blinkit grocery dataset...")
def load_blinkit_data() -> pd.DataFrame:
    df = pd.read_excel(DATA_PATH, sheet_name="BlinkIT Grocery Data")
    df.columns = [str(c).strip().replace(" ", "_") for c in df.columns]
    if "Outlet__Identifier" in df.columns:
        df = df.rename(columns={"Outlet__Identifier": "Outlet_Identifier"})

    df["Item_Fat_Content_Raw"] = df["Item_Fat_Content"].astype(str)
    df["Item_Fat_Content"] = df["Item_Fat_Content"].replace(
        {"LF": "Low Fat", "low fat": "Low Fat", "reg": "Regular"}
    )
    return df


def kpi_card_html(label: str, value: str, sub: str, accent: str) -> str:
    return (
        f'<div class="kpi-card" style="border-top: 4px solid {accent};">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-sub">{sub}</div>'
        f"</div>"
    )


def render_kpi_grid(cards: list[tuple[str, str, str, str]]) -> None:
    inner = "".join(kpi_card_html(lbl, val, sub, acc) for lbl, val, sub, acc in cards)
    st.markdown(f'<div class="kpi-grid">{inner}</div>', unsafe_allow_html=True)


def style_plotly_fig(fig: go.Figure, height: int = 380, margin_r: int = 24, show_legend: bool = True) -> go.Figure:
    fig.update_layout(
        height=height,
        autosize=True,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="sans-serif", size=12, color=SLATE_TEXT),
        margin=dict(l=12, r=margin_r, t=46, b=56 if show_legend else 28),
        title=dict(x=0.0, xanchor="left", font=dict(size=14, color=NAVY_PRIMARY)),
        legend=dict(orientation="h", yanchor="top", y=-0.16, xanchor="center", x=0.5, title_text=""),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#F1F5F9", zeroline=False, automargin=True)
    fig.update_yaxes(showgrid=False, zeroline=False, automargin=True)
    return fig


def render_chart(fig: go.Figure) -> None:
    st.plotly_chart(fig, config={"displayModeBar": False, "responsive": True})


def format_metric_text(val: float, metric_choice: str) -> str:
    if metric_choice == "Total Sales ($)":
        return f"${val / 1000:.1f}K"
    if metric_choice == "Average Sales ($)":
        return f"${val:,.2f}"
    if metric_choice == "Item Count":
        return f"{int(round(val)):,}"
    return f"{val:.2f}"


def main() -> None:
    df = load_blinkit_data()

    # ---------------------------------------------------------
    # Sidebar Filters
    # ---------------------------------------------------------
    with st.sidebar:
        st.markdown("## 🛒 Blinkit Filter Panel")
        st.caption("Slice all KPIs, charts, and tables dynamically.")

        loc_options = sorted(df["Outlet_Location_Type"].unique().tolist())
        sel_loc = st.multiselect("Outlet Location Tier", loc_options, default=loc_options)

        size_options = ["High", "Medium", "Small"]
        sel_size = st.multiselect("Outlet Size", size_options, default=size_options)

        type_options = sorted(df["Outlet_Type"].unique().tolist())
        sel_type = st.multiselect("Outlet Type", type_options, default=type_options)

        fat_options = ["Low Fat", "Regular"]
        sel_fat = st.multiselect("Item Fat Content", fat_options, default=fat_options)

        year_options = sorted(df["Outlet_Establishment_Year"].unique().tolist())
        sel_years = st.multiselect("Establishment Year", year_options, default=year_options)

        cat_options = sorted(df["Item_Type"].unique().tolist())
        sel_cats = st.multiselect("Item Category (16)", cat_options, default=cat_options)

        filtered = df[
            df["Outlet_Location_Type"].isin(sel_loc)
            & df["Outlet_Size"].isin(sel_size)
            & df["Outlet_Type"].isin(sel_type)
            & df["Item_Fat_Content"].isin(sel_fat)
            & df["Outlet_Establishment_Year"].isin(sel_years)
            & df["Item_Type"].isin(sel_cats)
        ].copy()

        st.divider()
        st.metric(
            label="Active Records",
            value=f"{len(filtered):,} / {len(df):,}",
            delta=f"{len(filtered) / len(df) * 100:.1f}% of catalog",
        )
        st.caption(
            "Data Integrity Note: All 1,463 missing `Item_Weight` rows (2018 stores `OUT019` & `OUT027`) "
            "are intentionally preserved to prevent silent $204.5K revenue loss."
        )

    # ---------------------------------------------------------
    # Hero Header
    # ---------------------------------------------------------
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-title">🛒 Blinkit Grocery Sales Data Analysis & BI Dashboard</div>
            <p class="hero-sub">
                Interactive Business Intelligence Workbench • Cross-Verified Across Excel, PostgreSQL/SQL, Python & Power BI
                (<b>8,523</b> Records | <b>1,559</b> SKUs | <b>10</b> Outlets)
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if filtered.empty:
        st.warning("No records match the current filter selection. Please select at least one option in each sidebar filter.")
        return

    # ---------------------------------------------------------
    # Headline KPI Strip
    # ---------------------------------------------------------
    total_sales = filtered["Sales"].sum()
    avg_sales = filtered["Sales"].mean()
    n_items = len(filtered)
    n_skus = filtered["Item_Identifier"].nunique()
    n_outlets = filtered["Outlet_Identifier"].nunique()
    avg_rating = filtered["Rating"].mean()

    render_kpi_grid(
        [
            (
                "Total Sales",
                f"${total_sales / 1e6:.2f}M" if total_sales >= 1e6 else f"${total_sales:,.2f}",
                f"${total_sales:,.2f} exact revenue",
                GREEN_PRIMARY,
            ),
            ("Average Sales", f"${avg_sales:,.2f}", "Mean revenue per item record", NAVY_PRIMARY),
            ("No. of Items", f"{n_items:,}", f"{n_skus:,} unique SKUs • {n_outlets} outlets", GOLD_ACCENT),
            ("Average Rating", f"{avg_rating:.2f} / 5.0", f"{avg_rating:.4f} exact mean satisfaction", TEAL_ACCENT),
        ]
    )

    # ---------------------------------------------------------
    # Main Navigation Tabs
    # ---------------------------------------------------------
    tab_overview, tab_deepdive, tab_audit, tab_artifacts = st.tabs(
        [
            "📊 Executive Overview",
            "🏬 Outlets & Category Matrix",
            "🔍 Data Quality Audit",
            "💻 SQL, Artifacts & Export",
        ]
    )

    # =========================================================
    # TAB 1: EXECUTIVE OVERVIEW (All 7 Blinkit Business Cuts)
    # =========================================================
    with tab_overview:
        metric_choice = st.radio(
            "Active Dashboard Metric (mirrors Power BI KPI Switcher):",
            ["Total Sales ($)", "Average Sales ($)", "Item Count", "Average Rating"],
            horizontal=True,
        )

        metric_map = {
            "Total Sales ($)": ("Sales", "sum", "$,.0f", "Total Sales ($)", "Sales"),
            "Average Sales ($)": ("Sales", "mean", "$,.2f", "Average Sales ($)", "Avg Sales"),
            "Item Count": ("Sales", "count", ",d", "Item Count", "Items"),
            "Average Rating": ("Rating", "mean", ".2f", "Average Rating", "Rating"),
        }
        col_name, agg_fn, fmt_str, axis_label, short_lbl = metric_map[metric_choice]

        # Row 1: Fat Content Donut + 16 Item Types Horizontal Bar
        c1, c2 = st.columns([1.0, 1.35])

        with c1:
            fat_df = (
                filtered.groupby("Item_Fat_Content", as_index=False)
                .agg(
                    Total_Sales=("Sales", "sum"),
                    Avg_Sales=("Sales", "mean"),
                    Item_Count=("Sales", "count"),
                    Avg_Rating=("Rating", "mean"),
                )
            )
            fat_val_col = {
                "Total Sales ($)": "Total_Sales",
                "Average Sales ($)": "Avg_Sales",
                "Item Count": "Item_Count",
                "Average Rating": "Avg_Rating",
            }[metric_choice]

            fig_fat = px.pie(
                fat_df,
                names="Item_Fat_Content",
                values=fat_val_col,
                hole=0.56,
                color="Item_Fat_Content",
                color_discrete_map={"Low Fat": GREEN_PRIMARY, "Regular": GOLD_ACCENT},
                title=f"1. {short_lbl} by Fat Content",
            )
            fig_fat.update_traces(
                textposition="inside",
                textinfo="percent+label",
                hovertemplate="<b>%{label}</b><br>Value: %{value:,.2f}<br>Share: %{percent}<extra></extra>",
            )
            center_txt = (
                f"<b>${total_sales/1e6:.2f}M</b><br>Total"
                if metric_choice == "Total Sales ($)"
                else f"<b>{n_items:,}</b><br>Items"
                if metric_choice == "Item Count"
                else f"<b>${avg_sales:.2f}</b><br>Avg"
                if metric_choice == "Average Sales ($)"
                else f"<b>{avg_rating:.2f}</b><br>Rating"
            )
            fig_fat.add_annotation(text=center_txt, x=0.5, y=0.5, showarrow=False, font=dict(size=15, color=SLATE_TEXT))
            render_chart(style_plotly_fig(fig_fat, height=430))

        with c2:
            cat_df = (
                filtered.groupby("Item_Type", as_index=False)[col_name]
                .agg(agg_fn)
                .rename(columns={col_name: "Metric"})
                .sort_values("Metric", ascending=True)
            )
            fig_cat = px.bar(
                cat_df,
                x="Metric",
                y="Item_Type",
                orientation="h",
                text="Metric",
                color="Metric",
                color_continuous_scale=["#1F4E79", "#2E7D32", "#D97706"],
                title=f"2. {short_lbl} by Category ({len(cat_df)})",
            )
            fig_cat.update_traces(
                texttemplate="%{text:" + fmt_str + "}",
                textposition="outside",
                cliponaxis=False,
            )
            fig_cat.update_layout(coloraxis_showscale=False, xaxis_title=axis_label, yaxis_title="")
            xmax = cat_df["Metric"].max() * 1.30 if len(cat_df) else 1
            fig_cat.update_xaxes(range=[0, xmax])
            render_chart(style_plotly_fig(fig_cat, height=430, margin_r=56, show_legend=False))

        # Row 2: Fat Content by Tier + Establishment Year Trend
        c3, c4 = st.columns(2)

        with c3:
            tier_fat = (
                filtered.groupby(["Outlet_Location_Type", "Item_Fat_Content"], as_index=False)[col_name]
                .agg(agg_fn)
                .rename(columns={col_name: "Metric"})
            )
            fig_tf = px.bar(
                tier_fat,
                x="Outlet_Location_Type",
                y="Metric",
                color="Item_Fat_Content",
                barmode="group",
                text="Metric",
                color_discrete_map={"Low Fat": GREEN_PRIMARY, "Regular": GOLD_ACCENT},
                title=f"3. {short_lbl}: Fat Content by Tier",
            )
            fig_tf.update_traces(texttemplate="%{text:" + fmt_str + "}", textposition="outside", cliponaxis=False)
            fig_tf.update_layout(xaxis_title="Outlet Location Tier", yaxis_title=axis_label, legend_title="")
            if len(tier_fat):
                fig_tf.update_yaxes(range=[0, tier_fat["Metric"].max() * 1.18])
            render_chart(style_plotly_fig(fig_tf, height=390))

        with c4:
            yr_df = (
                filtered.groupby("Outlet_Establishment_Year", as_index=False)
                .agg(Metric=(col_name, agg_fn), Outlets=("Outlet_Identifier", "nunique"))
                .sort_values("Outlet_Establishment_Year")
            )
            fig_yr = go.Figure()
            fig_yr.add_trace(
                go.Scatter(
                    x=yr_df["Outlet_Establishment_Year"],
                    y=yr_df["Metric"],
                    mode="lines+markers",
                    fill="tozeroy",
                    fillcolor="rgba(247, 203, 5, 0.25)",
                    line=dict(color=NAVY_PRIMARY, width=3),
                    marker=dict(size=8, color=GREEN_PRIMARY, line=dict(color="#FFFFFF", width=1.5)),
                    customdata=yr_df["Outlets"],
                    hovertemplate="Year %{x}<br>Value: %{y:,.2f}<br>Outlets Opened: %{customdata}<extra></extra>",
                )
            )
            fig_yr.update_layout(
                title=f"4. {short_lbl} by Est. Year (2011–2022)",
                xaxis_title="Outlet Establishment Year",
                yaxis_title=axis_label,
                xaxis=dict(
                    tickmode="array",
                    tickvals=yr_df["Outlet_Establishment_Year"].tolist(),
                    tickangle=-30,
                    range=[2010.2, 2022.9],
                ),
            )
            if len(yr_df):
                ymin = yr_df["Metric"].min() * 0.72 if metric_choice != "Average Rating" else 3.5
                ymax = yr_df["Metric"].max() * 1.28
                fig_yr.update_yaxes(range=[ymin, ymax])
                if 2018 in yr_df["Outlet_Establishment_Year"].values:
                    val_2018 = yr_df.loc[yr_df["Outlet_Establishment_Year"] == 2018, "Metric"].iloc[0]
                    lbl_2018 = (
                        f"{format_metric_text(val_2018, metric_choice)} (2 stores)"
                        if metric_choice == "Total Sales ($)"
                        else f"2018: {format_metric_text(val_2018, metric_choice)}"
                    )
                    fig_yr.add_annotation(
                        x=2018,
                        y=val_2018,
                        text=lbl_2018,
                        showarrow=True,
                        arrowhead=2,
                        ax=0,
                        ay=-30,
                        bgcolor="#FEF3C7",
                        bordercolor=GOLD_ACCENT,
                        font=dict(size=11),
                    )
                for edge_yr, ax_off, ay_off in ((2011, 20, 18), (2022, -18, 18)):
                    if edge_yr in yr_df["Outlet_Establishment_Year"].values:
                        ev = yr_df.loc[yr_df["Outlet_Establishment_Year"] == edge_yr, "Metric"].iloc[0]
                        fig_yr.add_annotation(
                            x=edge_yr,
                            y=ev,
                            text=format_metric_text(ev, metric_choice),
                            showarrow=False,
                            xshift=ax_off,
                            yshift=ay_off,
                            font=dict(size=10.5, color=SLATE_TEXT),
                        )
            render_chart(style_plotly_fig(fig_yr, height=390, show_legend=False))

        # Row 3: Outlet Size Donut + Outlet Location Bar
        c5, c6 = st.columns(2)

        with c5:
            sz_df = (
                filtered.groupby("Outlet_Size", as_index=False)[col_name]
                .agg(agg_fn)
                .rename(columns={col_name: "Metric"})
            )
            fig_sz = px.pie(
                sz_df,
                names="Outlet_Size",
                values="Metric",
                hole=0.52,
                color="Outlet_Size",
                color_discrete_map={"Medium": GREEN_PRIMARY, "Small": GOLD_ACCENT, "High": NAVY_PRIMARY},
                title=f"5. {short_lbl} by Outlet Size",
            )
            fig_sz.update_traces(textposition="inside", textinfo="percent+label")
            render_chart(style_plotly_fig(fig_sz, height=360))

        with c6:
            loc_df = (
                filtered.groupby("Outlet_Location_Type", as_index=False)[col_name]
                .agg(agg_fn)
                .rename(columns={col_name: "Metric"})
                .sort_values("Metric", ascending=True)
            )
            fig_loc = px.bar(
                loc_df,
                x="Metric",
                y="Outlet_Location_Type",
                orientation="h",
                text="Metric",
                color="Outlet_Location_Type",
                color_discrete_map={"Tier 3": GOLD_ACCENT, "Tier 2": GREEN_PRIMARY, "Tier 1": NAVY_PRIMARY},
                title=f"6. {short_lbl} by Location Tier",
            )
            fig_loc.update_traces(texttemplate="%{text:" + fmt_str + "}", textposition="outside", cliponaxis=False)
            fig_loc.update_layout(showlegend=False, xaxis_title=axis_label, yaxis_title="")
            if len(loc_df):
                fig_loc.update_xaxes(range=[0, loc_df["Metric"].max() * 1.20])
            render_chart(style_plotly_fig(fig_loc, height=360, margin_r=52, show_legend=False))

        # Row 4: Outlet Type Scorecard
        st.markdown('<div class="section-hdr">7. Comprehensive Outlet Type Scorecard Matrix</div>', unsafe_allow_html=True)
        ot_df = (
            filtered.groupby("Outlet_Type", as_index=False)
            .agg(
                Total_Sales=("Sales", "sum"),
                No_of_Items=("Sales", "count"),
                Average_Sales=("Sales", "mean"),
                Average_Rating=("Rating", "mean"),
                Total_Visibility=("Item_Visibility", "sum"),
            )
            .sort_values("Total_Sales", ascending=False)
        )
        ot_df["Sales_Share_Pct"] = ot_df["Total_Sales"] / ot_df["Total_Sales"].sum() * 100.0
        ot_df = ot_df[
            ["Outlet_Type", "Total_Sales", "Sales_Share_Pct", "No_of_Items", "Average_Sales", "Average_Rating", "Total_Visibility"]
        ]
        st.dataframe(
            ot_df,
            width="stretch",
            hide_index=True,
            column_config={
                "Outlet_Type": st.column_config.TextColumn("Outlet Type"),
                "Total_Sales": st.column_config.NumberColumn("Total Sales ($)", format="$%,.2f"),
                "Sales_Share_Pct": st.column_config.ProgressColumn("Sales Share (%)", format="%.2f%%", min_value=0, max_value=100),
                "No_of_Items": st.column_config.NumberColumn("No. of Items", format="%d"),
                "Average_Sales": st.column_config.NumberColumn("Avg Sales ($)", format="$%.2f"),
                "Average_Rating": st.column_config.NumberColumn("Avg Rating", format="%.2f"),
                "Total_Visibility": st.column_config.NumberColumn("Visibility Sum", format="%.2f"),
            },
        )

        st.markdown(
            """
            <div class="insight-box">
                <b>Key Executive Findings:</b>
                <b>Low Fat</b> generates <b>64.60%</b> ($776.32K) of total revenue at virtually identical unit ticket ($140.71 vs. $141.50).
                <b>Supermarket Type1</b> dominates format share (<b>65.54%</b>), while <b>Tier 3</b> cities lead geographically (<b>39.29%</b>).
                The <b>2018 establishment peak ($204.52K)</b> occurs strictly because two outlets (<code>OUT019</code> & <code>OUT027</code>) launched in 2018.
            </div>
            """,
            unsafe_allow_html=True,
        )

    # =========================================================
    # TAB 2: OUTLETS & CATEGORY DEEP-DIVE
    # =========================================================
    with tab_deepdive:
        st.markdown('<div class="section-hdr">Granular Performance Across All 10 Outlets (OUT010–OUT049)</div>', unsafe_allow_html=True)
        outlet_df = (
            filtered.groupby(
                ["Outlet_Identifier", "Outlet_Type", "Outlet_Size", "Outlet_Location_Type", "Outlet_Establishment_Year"],
                as_index=False,
            )
            .agg(
                Items=("Sales", "count"),
                Total_Sales=("Sales", "sum"),
                Avg_Sales=("Sales", "mean"),
                Avg_Rating=("Rating", "mean"),
                Weight_Nulls=("Item_Weight", lambda s: int(s.isna().sum())),
            )
            .sort_values("Total_Sales", ascending=True)
        )

        fig_out = px.bar(
            outlet_df,
            x="Total_Sales",
            y="Outlet_Identifier",
            color="Outlet_Type",
            orientation="h",
            text="Total_Sales",
            color_discrete_map={
                "Supermarket Type1": GREEN_PRIMARY,
                "Supermarket Type2": TEAL_ACCENT,
                "Supermarket Type3": NAVY_PRIMARY,
                "Grocery Store": GOLD_ACCENT,
            },
            title="Outlet-Level Total Sales Comparison (All 8 Supermarkets Average ~$129K–$133K Each)",
        )
        fig_out.update_traces(texttemplate="$%{text:,.0f}", textposition="outside", cliponaxis=False)
        if len(outlet_df):
            fig_out.update_xaxes(range=[0, outlet_df["Total_Sales"].max() * 1.18])
        render_chart(style_plotly_fig(fig_out, height=430, margin_r=52))

        st.dataframe(
            outlet_df.sort_values("Total_Sales", ascending=False),
            width="stretch",
            hide_index=True,
            column_config={
                "Outlet_Identifier": "Outlet ID",
                "Outlet_Type": "Format",
                "Outlet_Size": "Size",
                "Outlet_Location_Type": "Tier",
                "Outlet_Establishment_Year": st.column_config.NumberColumn("Est. Year", format="%d"),
                "Items": st.column_config.NumberColumn("Items", format="%d"),
                "Total_Sales": st.column_config.NumberColumn("Total Sales ($)", format="$%,.2f"),
                "Avg_Sales": st.column_config.NumberColumn("Avg Sales ($)", format="$%.2f"),
                "Avg_Rating": st.column_config.NumberColumn("Avg Rating", format="%.2f"),
                "Weight_Nulls": st.column_config.NumberColumn("Weight Nulls", format="%d"),
            },
        )

        st.markdown('<div class="section-hdr">16-Category × Fat Content Cross-Tabulation</div>', unsafe_allow_html=True)
        ct = filtered.pivot_table(
            index="Item_Type",
            columns="Item_Fat_Content",
            values="Sales",
            aggfunc=["sum", "count"],
            fill_value=0,
        )
        ct_flat = pd.DataFrame(index=ct.index)
        for fat_lbl in ["Low Fat", "Regular"]:
            ct_flat[f"{fat_lbl} Sales ($)"] = ct[("sum", fat_lbl)] if ("sum", fat_lbl) in ct.columns else 0.0
            ct_flat[f"{fat_lbl} Items"] = ct[("count", fat_lbl)] if ("count", fat_lbl) in ct.columns else 0
        ct_flat["Total Sales ($)"] = ct_flat["Low Fat Sales ($)"] + ct_flat["Regular Sales ($)"]
        ct_flat = ct_flat.sort_values("Total Sales ($)", ascending=False).reset_index()

        st.dataframe(
            ct_flat,
            width="stretch",
            hide_index=True,
            column_config={
                "Item_Type": "Category",
                "Low Fat Sales ($)": st.column_config.NumberColumn(format="$%,.2f"),
                "Regular Sales ($)": st.column_config.NumberColumn(format="$%,.2f"),
                "Total Sales ($)": st.column_config.NumberColumn(format="$%,.2f"),
            },
        )

    # =========================================================
    # TAB 3: DATA QUALITY AUDIT
    # =========================================================
    with tab_audit:
        st.markdown('<div class="section-hdr">Programmatic Data Quality & Cross-Tool Reconciliation Audit</div>', unsafe_allow_html=True)

        raw_counts = df["Item_Fat_Content_Raw"].value_counts()
        clean_counts = df["Item_Fat_Content"].value_counts()
        null_weights = int(df["Item_Weight"].isna().sum())
        zero_vis = int((df["Item_Visibility"] == 0).sum())
        dup_count = int(df.duplicated().sum())

        render_kpi_grid(
            [
                ("Duplicate Rows", f"{dup_count}", "Verified across all 8,523 records", GREEN_PRIMARY),
                ("Normalized Labels", f"{int(raw_counts.get('low fat', 0))}", "'low fat' unified into 'Low Fat'", GOLD_ACCENT),
                ("Structural Nulls", f"{null_weights:,}", "100% in 2018 stores OUT019 & OUT027", NAVY_PRIMARY),
                ("Zero-Visibility SKUs", f"{zero_vis:,}", f"{zero_vis / len(df) * 100:.2f}% flagged for catalog audit", TEAL_ACCENT),
            ]
        )

        ac1, ac2 = st.columns(2)
        with ac1:
            frag_df = pd.DataFrame(
                {
                    "Label": ["Low Fat<br>(Canonical)", "Regular<br>(Canonical)", "low fat<br>(Dirty Raw)"],
                    "Records": [
                        int(clean_counts.get("Low Fat", 0)),
                        int(clean_counts.get("Regular", 0)),
                        int(raw_counts.get("low fat", 0)),
                    ],
                    "State": ["Normalized", "Normalized", "Raw Fragment"],
                }
            )
            fig_frag = px.bar(
                frag_df,
                x="Label",
                y="Records",
                color="State",
                text="Records",
                color_discrete_map={"Normalized": GREEN_PRIMARY, "Raw Fragment": "#DC2626"},
                title="Item_Fat_Content Normalization Audit",
            )
            fig_frag.update_traces(textposition="outside", cliponaxis=False)
            fig_frag.update_layout(xaxis_title="", yaxis_title="Records")
            fig_frag.update_yaxes(range=[0, frag_df["Records"].max() * 1.18])
            render_chart(style_plotly_fig(fig_frag, height=370))

        with ac2:
            audit_df = pd.DataFrame(
                {
                    "Check": [
                        "Valid Weights<br>(8 Stores)",
                        "Missing Weights<br>(OUT019+027)",
                        "Non-Zero<br>Visibility",
                        "Zero Visibility<br>(0.0)",
                    ],
                    "Count": [len(df) - null_weights, null_weights, len(df) - zero_vis, zero_vis],
                }
            )
            fig_aud = px.bar(
                audit_df,
                x="Check",
                y="Count",
                text="Count",
                color="Check",
                color_discrete_sequence=[GREEN_PRIMARY, GOLD_ACCENT, NAVY_PRIMARY, "#DC2626"],
                title="Null Item_Weight & Zero-Visibility Audit (n = 8,523)",
            )
            fig_aud.update_traces(textposition="outside", cliponaxis=False)
            fig_aud.update_layout(showlegend=False, xaxis_title="", yaxis_title="Records")
            fig_aud.update_yaxes(range=[0, audit_df["Count"].max() * 1.18])
            render_chart(style_plotly_fig(fig_aud, height=370, show_legend=False))

        st.markdown('<div class="section-hdr">Cross-Tool Defect Log Caught & Resolved</div>', unsafe_allow_html=True)
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Layer / Tool": "Power BI KPI Card",
                        "Detected Defect": "Displayed '$8,523' (currency prefix on integer count) & truncated 3.9659 to '3.9'",
                        "Resolution in Pipeline": "Verified true integer 8,523 & 3.97 rating across SQL, Python & Streamlit",
                    },
                    {
                        "Layer / Tool": "Excel Dashboard",
                        "Detected Defect": "Clipped '64.6%' donut label to '6...' and showed '(blank)' in Location slicer",
                        "Resolution in Pipeline": "Explicit SQL GROUP BY & clean interactive Plotly charts with zero clipping",
                    },
                    {
                        "Layer / Tool": "Raw Excel vs. CSV",
                        "Detected Defect": "Trailing space in 'Outlet _Identifier' header & extra 'Sr. no' column",
                        "Resolution in Pipeline": "Automated header strip/collapse & schema alignment on ingestion",
                    },
                    {
                        "Layer / Tool": "Naive Null Handling",
                        "Detected Defect": "Calling dropna() drops 1,463 rows = $204,522.26 (17.02%) in OUT019 & OUT027",
                        "Resolution in Pipeline": "Retained all 8,523 records while isolating missing weights in QA diagnostics",
                    },
                ]
            ),
            width="stretch",
            hide_index=True,
        )

    # =========================================================
    # TAB 4: SQL, ARTIFACTS & EXPORT
    # =========================================================
    with tab_artifacts:
        c_left, c_right = st.columns([1.25, 1.0])
        with c_left:
            st.markdown('<div class="section-hdr">PostgreSQL / SQL Implementation (BlinkIt_SQL.sql)</div>', unsafe_allow_html=True)
            if os.path.exists(SQL_PATH):
                with open(SQL_PATH, "r", encoding="utf-8") as f:
                    sql_src = f.read()
                st.code(sql_src, language="sql")
            else:
                st.info("BlinkIt_SQL.sql not found in repository root.")

        with c_right:
            st.markdown('<div class="section-hdr">Filtered Dataset Preview & Export</div>', unsafe_allow_html=True)
            st.dataframe(filtered.head(50), width="stretch", height=340, hide_index=True)

            csv_bytes = filtered.to_csv(index=False).encode("utf-8")
            st.download_button(
                label=f"⬇️ Download Filtered Data ({len(filtered):,} rows CSV)",
                data=csv_bytes,
                file_name="blinkit_filtered_analysis.csv",
                mime="text/csv",
                width="stretch",
            )

            st.markdown(
                """
                <div class="insight-box">
                    <b>Project Credits</b><br>
                    • <b>Author:</b> Muskan Choudhary (Enrollment No.: 0201230203, B.Tech CSE VII Sem)<br>
                    • <b>Institution:</b> Faculty of Engineering & Technology, Jagannath University, Jaipur<br>
                    • <b>Stack:</b> Microsoft Excel • PostgreSQL/SQL • Python (Pandas, Plotly) • Power BI • Streamlit
                </div>
                """,
                unsafe_allow_html=True,
            )


if __name__ == "__main__":
    main()
