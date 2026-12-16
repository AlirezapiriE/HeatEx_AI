from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from engine.properties import list_available_fluids
from engine.thermal_calculator import create_input_from_fluids, calculate_heat_exchanger
from ui.icons import icon
from ui.theme import load_theme
from assets.animated_exchanger import render_animated_exchanger
ROOT = Path(__file__).parent
st.set_page_config(
    page_title="HeatEx AI | Thermal & Energy Intelligence",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_theme()

# -------------------- Session state --------------------
if "page" not in st.session_state:
    st.session_state.page = "داشبورد"
if "project_name" not in st.session_state:
    st.session_state.project_name = "پروژه نمونه مبدل آب به آب"

# -------------------- Sidebar --------------------
with st.sidebar:
    st.markdown(
        f"""
        <div class="brand-lockup">
            <div class="brand-mark">{icon("heat", 29)}</div>
            <div>
                <div class="brand-name">HeatEx <span>AI</span></div>
                <div class="brand-caption">THERMAL INTELLIGENCE</div>
            </div>
        </div>
        <div class="sidebar-rule"></div>
        <div class="nav-caption">فضای کاری</div>
        """,
        unsafe_allow_html=True,
    )

    pages = [
        ("داشبورد", "grid"),
        ("مرکز طراحی مبدل", "heat"),
        ("تحلیل و نمودارها", "chart"),
        ("بازار انرژی", "globe"),
        ("مدیریت پروژه‌ها", "folder"),
        ("منابع داده و تنظیمات", "settings"),
    ]
    for label, icon_name in pages:
        active = st.session_state.page == label
        if st.button(
            f"{'▰' if active else ' '}  {label}",
            key=f"nav_{label}",
            use_container_width=True,
            type="primary" if active else "secondary",
        ):
            st.session_state.page = label
            st.rerun()

    st.markdown(
        """
        <div class="sidebar-bottom">
            <div class="system-state"><span class="state-dot"></span> هسته محاسبات آماده توسعه</div>
            <div class="system-meta">نسخه توسعه‌ای ۰.۲ · اجرای محلی</div>
            <div class="system-meta">LOCAL ENGINEERING WORKSPACE</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# -------------------- Header --------------------
st.markdown(
    f"""
    <div class="topline">
      <div>
        <div class="eyebrow">ENGINEERING WORKSPACE <span class="eyebrow-sep">/</span> 01</div>
        <div class="page-heading">{st.session_state.page}</div>
        <div class="page-subtitle">محیط یکپارچه تحلیل حرارتی، طراحی مبدل و پایش بازار انرژی</div>
      </div>
      <div class="top-actions">
        <div class="mode-pill"><span class="state-dot"></span> LOCAL MODE</div>
        <div class="avatar-mark">HX</div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

def metric_card(label, value, note, icon_name, accent="teal"):
    st.markdown(
        f"""
        <div class="metric-card accent-{accent}">
          <div class="metric-top">
            <span class="metric-label">{label}</span>
            <span class="metric-icon">{icon(icon_name, 21)}</span>
          </div>
          <div class="metric-value">{value}</div>
          <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

def market_card(name, symbol, category, note):
    st.markdown(
        f"""
        <div class="market-card">
          <div class="market-card-head">
            <div>
              <div class="market-name">{name}</div>
              <div class="market-category">{category}</div>
            </div>
            <div class="market-symbol">{symbol}</div>
          </div>
          <div class="market-value">— <span>داده متصل نشده</span></div>
          <div class="market-foot"><span class="muted-dot"></span>{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

if st.session_state.page == "داشبورد":
    st.markdown(
        """
        <section class="hero-panel">
          <div class="hero-copy">
            <div class="hero-kicker">SMART THERMAL DESIGN PLATFORM</div>
            <div class="hero-title">از داده فرایندی تا تصمیم مهندسی</div>
            <div class="hero-description">
              طراحی اولیه، ارزیابی عملکرد و تحلیل اقتصادی مبدل‌های حرارتی پوسته و لوله
              در یک محیط حرفه‌ای و یکپارچه.
            </div>
            <div class="hero-tags">
              <span> SHELL & TUBE </span><span> AUTOMATIC WORKFLOW </span><span> SI UNITS </span>
            </div>
          </div>
          <div class="hero-visual">
            <div class="visual-orbit orbit-one"></div>
            <div class="visual-orbit orbit-two"></div>
            <div class="hx-vessel">
              <div class="hx-shell"></div>
              <div class="hx-head left-head"></div>
              <div class="hx-head right-head"></div>
              <div class="hx-tubes"><i></i><i></i><i></i><i></i><i></i></div>
              <div class="hx-nozzle nozzle-top"></div>
              <div class="hx-nozzle nozzle-bottom"></div>
            </div>
            <div class="flow-label hot-label">HOT SIDE</div>
            <div class="flow-label cold-label">COLD SIDE</div>
          </div>
          <div class="hero-index">HX / 001</div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-heading"><div><span class="section-kicker">SYSTEM OVERVIEW</span><h3>نمای کلی سامانه</h3></div><span class="section-aside">وضعیت محیط توسعه</span></div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1: metric_card("نوع تجهیز", "S&T", "مبدل پوسته و لوله", "heat")
    with c2: metric_card("روش طراحی", "AUTO", "گردش‌کار طراحی خودکار", "sliders", "gold")
    with c3: metric_card("وضعیت موتور", "READY", "آماده اتصال محاسبات", "activity")
    with c4: metric_card("حالت اجرا", "LOCAL", "قابل توسعه برای آفلاین", "laptop", "blue")

    st.markdown('<div class="section-heading section-gap"><div><span class="section-kicker">ENERGY MARKET MONITOR</span><h3>نمای سریع بازار انرژی</h3></div><span class="section-aside">اتصال منابع داده در گام بعدی</span></div>', unsafe_allow_html=True)
    market_cols = st.columns(4, gap="medium")
    market_items = [
        ("نفت برنت", "BRN", "CRUDE OIL", "منبع زنده هنوز پیکربندی نشده"),
        ("نفت WTI", "WTI", "CRUDE OIL", "منبع زنده هنوز پیکربندی نشده"),
        ("گاز طبیعی", "NG", "NATURAL GAS", "منبع زنده هنوز پیکربندی نشده"),
        ("طلا", "Au", "PRECIOUS METAL", "منبع زنده هنوز پیکربندی نشده"),
    ]
    for col, item in zip(market_cols, market_items):
        with col:
            market_card(*item)

    st.markdown('<div class="section-heading section-gap"><div><span class="section-kicker">ENGINEERING WORKFLOW</span><h3>مسیرهای اصلی کار</h3></div></div>', unsafe_allow_html=True)
    w1, w2, w3 = st.columns(3, gap="medium")
    workflow = [
        (w1, "01", "تعریف مسئله", "ورود دما، دبی جرمی و خواص دو جریان", "heat"),
        (w2, "02", "تحلیل حرارتی", "موازنه انرژی، LMTD، سطح و ضرایب انتقال حرارت", "chart"),
        (w3, "03", "گزارش مهندسی", "مستندسازی نتایج و خروجی قابل ارائه", "file"),
    ]
    for col, num, title, desc, ico in workflow:
        with col:
            st.markdown(
                f'<div class="workflow-card"><div class="workflow-number">{num}</div><div class="workflow-icon">{icon(ico,24)}</div><div class="workflow-title">{title}</div><div class="workflow-desc">{desc}</div><div class="workflow-arrow">↗</div></div>',
                unsafe_allow_html=True,
            )

    st.markdown('<div class="notice-line"> <span class="notice-icon">i</span> داده‌های بازار تا زمان اتصال منبع معتبر، عمداً به‌صورت عدد ساختگی نمایش داده نمی‌شوند.</div>', unsafe_allow_html=True)

elif st.session_state.page == "بازار انرژی":
    st.markdown('<div class="section-heading"><div><span class="section-kicker">GLOBAL COMMODITIES & FX</span><h3>مرکز پایش بازار انرژی و مواد اولیه</h3></div></div>', unsafe_allow_html=True)
    st.info("این صفحه در حال آماده‌سازی اتصال به منابع داده معتبر است. تا زمان پیکربندی API، هیچ قیمت زنده یا ساختگی نمایش داده نمی‌شود.")
    groups = [
        ("نفت خام و گاز", [("نفت برنت", "BRN", "CRUDE OIL", "قیمت مرجع جهانی"), ("نفت WTI", "WTI", "CRUDE OIL", "قیمت مرجع آمریکا"), ("گاز طبیعی", "NG", "NATURAL GAS", "شاخص بازار گاز")]),
        ("فرآورده‌های نفتی", [("گازوئیل", "DIESEL", "REFINED PRODUCTS", "قیمت مرجع فرآورده"), ("بنزین", "GAS", "REFINED PRODUCTS", "قیمت مرجع فرآورده"), ("نفت کوره", "FUEL", "REFINED PRODUCTS", "قیمت مرجع فرآورده"), ("سوخت جت", "JET", "REFINED PRODUCTS", "قیمت مرجع فرآورده")]),
        ("فلزات و ارز", [("طلا", "Au", "METALS", "قیمت جهانی"), ("نقره", "Ag", "METALS", "قیمت جهانی"), ("مس", "Cu", "INDUSTRIAL METALS", "قیمت جهانی"), ("دلار / یورو", "FX", "CURRENCY", "نرخ مرجع")]),
        ("بازار ایران", [("دلار بازار ایران", "USD/IRR", "IRAN MARKET", "نیازمند منبع داخلی معتبر"), ("طلای ۱۸ عیار", "18K", "IRAN MARKET", "نیازمند منبع داخلی معتبر"), ("سکه", "COIN", "IRAN MARKET", "نیازمند منبع داخلی معتبر")]),
    ]
    for title, items in groups:
        st.markdown(f'<div class="market-group-title">{title}</div>', unsafe_allow_html=True)
        cols = st.columns(3 if len(items) == 3 else 4, gap="medium")
        for col, item in zip(cols, items):
            with col:
                market_card(*item)

elif st.session_state.page == "مرکز طراحی مبدل":
    st.markdown('<div class="section-heading"><div><span class="section-kicker">THERMAL DESIGN WORKSPACE</span><h3>تعریف پروژه و داده‌های فرایندی</h3></div></div>', unsafe_allow_html=True)
    st.info("این فرم مستقیماً به موتور محاسباتی و خواص سیالات CoolProp متصل است.")
    st.text_input("نام پروژه", key="project_name")

    fluids = list_available_fluids()
    fluid_ids = [item["id"] for item in fluids]
    fluid_names = {item["id"]: item["name"] for item in fluids}
    def fluid_label(fluid_id):
        return fluid_names.get(fluid_id, fluid_id)
    default_fluid_index = fluid_ids.index("water") if "water" in fluid_ids else 0

    with st.form("heat_exchanger_design_form"):
        left, right = st.columns(2, gap="large")
        with left:
            st.markdown("### 🔥 جریان گرم")
            hot_fluid = st.selectbox("نوع سیال گرم", fluid_ids, index=default_fluid_index, format_func=fluid_label, key="design_hot_fluid")
            hot_in_c = st.number_input("دمای ورودی گرم (°C)", value=90.0, key="design_hot_in")
            hot_out_c = st.number_input("دمای خروجی گرم (°C)", value=60.0, key="design_hot_out")
            hot_flow = st.number_input("دبی جرمی گرم (kg/s)", min_value=0.001, value=1.5, key="design_hot_flow")
            hot_pressure_bar = st.number_input("فشار جریان گرم (bar)", min_value=0.01, value=1.01325, key="design_hot_pressure")
        with right:
            st.markdown("### ❄️ جریان سرد")
            cold_fluid = st.selectbox("نوع سیال سرد", fluid_ids, index=default_fluid_index, format_func=fluid_label, key="design_cold_fluid")
            cold_in_c = st.number_input("دمای ورودی سرد (°C)", value=25.0, key="design_cold_in")
            cold_out_c = st.number_input("دمای خروجی سرد (°C)", value=50.0, key="design_cold_out")
            cold_flow = st.number_input("دبی جرمی سرد (kg/s)", min_value=0.001, value=1.8, key="design_cold_flow")
            cold_pressure_bar = st.number_input("فشار جریان سرد (bar)", min_value=0.01, value=1.01325, key="design_cold_pressure")

        st.markdown("### ⚙️ پارامترهای طراحی")
        p1, p2, p3 = st.columns(3)
        with p1:
            overall_u = st.number_input("ضریب کلی انتقال حرارت U (W/m².K)", min_value=1.0, value=500.0, key="design_u")
        with p2:
            fouling = st.number_input("مقاومت رسوب (m².K/W)", min_value=0.0, value=0.0002, format="%.6f", key="design_fouling")
        with p3:
            tube_passes = st.selectbox("تعداد پاس لوله", [1, 2, 4, 6, 8], index=1, key="design_tube_passes")
        p4, p5 = st.columns(2)
        with p4:
            tube_od_mm = st.number_input("قطر خارجی لوله (mm)", min_value=1.0, value=19.05, key="design_tube_od")
        with p5:
            tube_length = st.number_input("طول لوله (m)", min_value=0.1, value=5.0, key="design_tube_length")
        submitted = st.form_submit_button("محاسبه مهندسی مبدل", type="primary", use_container_width=True)

    if submitted:
        try:
            bundle = create_input_from_fluids(
                hot_fluid=hot_fluid, cold_fluid=cold_fluid,
                hot_in=hot_in_c + 273.15, hot_out=hot_out_c + 273.15,
                cold_in=cold_in_c + 273.15, cold_out=cold_out_c + 273.15,
                hot_mass_flow=hot_flow, cold_mass_flow=cold_flow,
                hot_pressure=hot_pressure_bar * 100000.0,
                cold_pressure=cold_pressure_bar * 100000.0,
                overall_u=overall_u, correction_factor=None,
                fouling_resistance=fouling, tube_od=tube_od_mm / 1000.0,
                tube_length=tube_length, tube_passes=tube_passes,
            )
            result = calculate_heat_exchanger(bundle["input"])
            st.session_state["last_heat_exchanger_result"] = result
            st.session_state["last_heat_exchanger_inputs"] = {"hot": bundle["hot_properties"], "cold": bundle["cold_properties"]}
        except Exception as exc:
            st.error(f"محاسبه انجام نشد: {exc}")

    result = st.session_state.get("last_heat_exchanger_result")
    properties = st.session_state.get("last_heat_exchanger_inputs")
    if result:
        st.markdown("---")
        st.markdown("### 📊 نتایج محاسبات مهندسی")
        if result["status"] == "SUCCESS":
            st.success("تراز انرژی قابل قبول است؛ اختلاف دو سمت حداکثر ۲٪ است.")
        else:
            st.error("تراز انرژی قابل قبول نیست. دبی‌ها یا دماها را بررسی کنید؛ نتایج صرفاً تخمینی‌اند.")
        m1, m2, m3 = st.columns(3)
        m1.metric("بار حرارتی طراحی", f'{result["design_heat_W"] / 1000:,.2f} kW')
        m2.metric("سطح موردنیاز", f'{result["required_area_m2"]:,.3f} m²')
        m3.metric("تعداد اولیه لوله‌ها", f'{result["tube_count"]:,}')
        m4, m5, m6 = st.columns(3)
        m4.metric("LMTD", f'{result["lmtd_K"]:.2f} K')
        m5.metric("ضریب تصحیح F", f'{result["correction_factor"]:.3f}')
        m6.metric("U مؤثر", f'{result["effective_u_W_m2K"]:.2f} W/m².K')
        st.markdown("#### کنترل موازنه انرژی")
        e1, e2, e3 = st.columns(3)
        e1.metric("بار سمت گرم", f'{result["heat_hot_W"] / 1000:,.2f} kW')
        e2.metric("بار سمت سرد", f'{result["heat_cold_W"] / 1000:,.2f} kW')
        e3.metric("خطای موازنه", f'{result["energy_balance_error_percent"]:.3f} %')
        if properties:
            st.markdown("#### خواص واقعی سیالات در دمای میانگین")
            rows = []
            for stream_name, prop in (("گرم", properties["hot"]), ("سرد", properties["cold"])):
                rows.append({
                    "جریان": stream_name, "سیال": prop.name,
                    "چگالی (kg/m³)": f"{prop.density_kg_m3:.3f}",
                    "ظرفیت گرمایی Cp (J/kg.K)": f"{prop.heat_capacity_J_kgK:.2f}",
                    "ویسکوزیته (Pa.s)": f"{prop.viscosity_Pa_s:.6g}",
                    "رسانندگی (W/m.K)": f"{prop.thermal_conductivity_W_mK:.5f}",
                    "منبع خواص": prop.source,
                })
            st.dataframe(rows, use_container_width=True, hide_index=True)
        st.caption("توجه مهندسی: تعداد لوله‌ها برآورد اولیه بر اساس سطح خارجی لوله است؛ طراحی نهایی به هندسه پوسته، آرایش و گام لوله، محدودیت‌های تیوب‌شیت و محاسبه افت فشار نیاز دارد.")
        st.markdown("---")
        st.markdown("### 🧊 شبیه‌سازی سه‌بعدی مبدل حرارتی")
        render_animated_exchanger(
            result=result,
            inputs=properties,
            height=700
        )
elif st.session_state.page == "تحلیل و نمودارها":
    st.markdown('<div class="section-heading"><div><span class="section-kicker">PERFORMANCE ANALYTICS</span><h3>تحلیل عملکرد و نمودارها</h3></div></div>', unsafe_allow_html=True)
    st.info("نمودارهای مهندسی پس از اتصال موتور محاسبات و دریافت داده‌های معتبر فعال می‌شوند.")
    x = [0, 1, 2, 3, 4]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=[90, 83, 76, 68, 60], mode="lines+markers", name="جریان گرم", line=dict(color="#F0A45D", width=3)))
    fig.add_trace(go.Scatter(x=x, y=[25, 31, 37, 44, 50], mode="lines+markers", name="جریان سرد", line=dict(color="#37CDB4", width=3)))
    fig.update_layout(
        template="plotly_dark", height=370, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(12,25,39,0.7)", font=dict(family="Vazirmatn", color="#C8D5E2"),
        margin=dict(l=20, r=20, t=30, b=20), legend=dict(orientation="h", y=1.12),
        xaxis_title="موقعیت نسبی در طول مبدل", yaxis_title="دما (°C)"
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption("نمودار بالا صرفاً نمونه نمایشی با داده فرضی است و نتیجه محاسبه پروژه محسوب نمی‌شود.")

elif st.session_state.page == "مدیریت پروژه‌ها":
    st.markdown('<div class="section-heading"><div><span class="section-kicker">PROJECT MANAGEMENT</span><h3>مدیریت پروژه‌های مهندسی</h3></div></div>', unsafe_allow_html=True)
    st.info("ذخیره‌سازی پروژه‌ها و بازیابی آن‌ها در مرحله بعد با پایگاه داده محلی اضافه می‌شود.")

else:
    st.markdown('<div class="section-heading"><div><span class="section-kicker">DATA & PREFERENCES</span><h3>منابع داده و تنظیمات سیستم</h3></div></div>', unsafe_allow_html=True)
    st.markdown("**حالت اجرا:** محلی (Local)")
    st.markdown("**واحدها:** SI")
    st.markdown("**منابع آنلاین:** هنوز پیکربندی نشده‌اند")
    st.markdown("**حالت آفلاین:** رابط کاربری و بخش‌های پایه محلی اجرا می‌شوند.")
    st.warning("برای فعال‌سازی داده‌های زنده بازار، باید منبع داده و کلید API معتبر تنظیم شود.")

st.markdown('<div class="app-footer">HEATEX AI <span>•</span> ADVANCED THERMAL & ENERGY INTELLIGENCE <span>•</span> ACADEMIC DEVELOPMENT BUILD</div>', unsafe_allow_html=True)
