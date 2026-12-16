from pathlib import Path
import shutil

app_path = Path(__file__).resolve().parent / "app.py"
if not app_path.exists():
    raise SystemExit(f"app.py پیدا نشد: {app_path}")

source = app_path.read_text(encoding="utf-8")
start_marker = 'elif st.session_state.page == "مرکز طراحی مبدل":'
end_marker = 'elif st.session_state.page == "تحلیل و نمودارها":'
if start_marker not in source or end_marker not in source:
    raise SystemExit("بخش‌های موردنظر پیدا نشدند؛ هیچ تغییری انجام نشد.")

if "from engine.properties import list_available_fluids" not in source:
    anchor = "import plotly.graph_objects as go"
    if anchor not in source:
        raise SystemExit("محل افزودن importها پیدا نشد.")
    source = source.replace(anchor, anchor + "\nfrom engine.properties import list_available_fluids\nfrom engine.thermal_calculator import create_input_from_fluids, calculate_heat_exchanger", 1)

start = source.index(start_marker)
end = source.index(end_marker, start)

new_block = r'''elif st.session_state.page == "مرکز طراحی مبدل":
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
'''

updated = source[:start] + new_block + "\n" + source[end:]
backup = app_path.with_name("app_before_engine_connection.py")
if not backup.exists():
    shutil.copy2(app_path, backup)
app_path.write_text(updated, encoding="utf-8")
print("اتصال موتور محاسباتی با موفقیت در app.py اعمال شد.")
print(f"نسخه پشتیبان ساخته شد: {backup}")
