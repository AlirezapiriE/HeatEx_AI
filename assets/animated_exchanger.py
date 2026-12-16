import math
import numpy as np
import plotly.graph_objects as go
import streamlit as st


def render_animated_exchanger(result=None, inputs=None, height=700, **kwargs):
    """Interactive conceptual 3D shell-and-tube exchanger for Streamlit."""
    if result is None:
        result = st.session_state.get("last_heat_exchanger_result", {})
    if inputs is None:
        inputs = st.session_state.get("last_heat_exchanger_inputs", {})

    def val(obj, key, default=None):
        return obj.get(key, default) if isinstance(obj, dict) else getattr(obj, key, default)

    count = int(val(result, "tube_count", 19) or 19)
    count = max(7, min(count, 37))
    q_kw = val(result, "design_heat_W")
    if q_kw is not None:
        q_kw = float(q_kw) / 1000

    # Compact triangular tube-bundle layout.
    candidates = []
    for r in range(-4, 5):
        for c in range(-4, 5):
            y = c * 0.25 + (0.125 if r % 2 else 0)
            z = r * 0.25
            if y*y + z*z <= 0.48:
                candidates.append((y, z))
    candidates.sort(key=lambda p: p[0]*p[0] + p[1]*p[1])
    points = candidates[:min(count, len(candidates))]
    if len(points) < 7:
        points = [(0,0),(.28,0),(-.28,0),(.14,.24),(-.14,.24),(.14,-.24),(-.14,-.24)]

    x0, x1, radius = -4.0, 4.0, 1.0
    fig = go.Figure()

    # Transparent shell.
    theta = np.linspace(0, 2*np.pi, 48)
    xx, tt = np.meshgrid(np.array([x0, x1]), theta)
    yy, zz = radius*np.cos(tt), radius*np.sin(tt)
    fig.add_trace(go.Surface(
        x=xx, y=yy, z=zz, surfacecolor=np.zeros_like(xx),
        colorscale=[[0, "#91A8B8"], [1, "#91A8B8"]],
        showscale=False, opacity=.16, hoverinfo="skip", name="پوسته مبدل"
    ))

    # Segmental baffles.
    for bx in (-2.4, -.8, .8, 2.4):
        th = np.linspace(-.88*np.pi, .88*np.pi, 80)
        fig.add_trace(go.Scatter3d(
            x=np.full_like(th, bx), y=.91*np.cos(th), z=.91*np.sin(th),
            mode="lines", line=dict(color="#AAB8C4", width=3),
            opacity=.48, showlegend=False, hoverinfo="skip"
        ))

    # Tube bundle.
    for i, (ty, tz) in enumerate(points):
        fig.add_trace(go.Scatter3d(
            x=[x0+.18, x1-.18], y=[ty, ty], z=[tz, tz],
            mode="lines", line=dict(color="#36B9F2" if i % 3 else "#83D9FF", width=5),
            name="لوله‌های سمت سرد" if i == 0 else None,
            showlegend=(i == 0), hovertemplate="لوله سمت سرد<extra></extra>"
        ))

    # Channel-head rings and nozzles.
    for xs in (x0-.38, x1+.38):
        th = np.linspace(0, 2*np.pi, 80)
        fig.add_trace(go.Scatter3d(
            x=np.full_like(th, xs), y=.72*np.cos(th), z=.72*np.sin(th),
            mode="lines", line=dict(color="#D2DEE7", width=5),
            showlegend=False, hoverinfo="skip"
        ))
    for nx, sign in ((-2.8, 1), (2.8, -1)):
        fig.add_trace(go.Scatter3d(
            x=[nx, nx], y=[0, 0], z=[.92, 1.52*sign],
            mode="lines", line=dict(color="#D6E0E8", width=9),
            showlegend=False, hoverinfo="skip"
        ))

    # Moving hot-side (red) and cold-side (blue) tracers.
    n = 34
    phase = np.linspace(0, 1, n, endpoint=False)
    red_x = x0 + phase*(x1-x0)
    red_y = .68*np.cos(phase*2*np.pi*3)
    red_z = .68*np.sin(phase*2*np.pi*3)
    fig.add_trace(go.Scatter3d(
        x=red_x, y=red_y, z=red_z, mode="markers",
        marker=dict(size=5.5, color="#FF594F", opacity=.96,
                    line=dict(width=.5, color="#FFE2DE")),
        name="جریان گرم - سمت پوسته"
    ))
    blue_points = [points[i % len(points)] for i in range(n)]
    blue_y = np.array([p[0] for p in blue_points])
    blue_z = np.array([p[1] for p in blue_points])
    blue_x = x1 - phase*(x1-x0)
    fig.add_trace(go.Scatter3d(
        x=blue_x, y=blue_y, z=blue_z, mode="markers",
        marker=dict(size=5, color="#29A9FF", opacity=1,
                    line=dict(width=.5, color="#D7F2FF")),
        name="جریان سرد - داخل لوله"
    ))
    red_idx, blue_idx = len(fig.data)-2, len(fig.data)-1

    frames = []
    for k in range(36):
        shift = k/36
        p = (phase + shift) % 1
        rp_x = x0 + p*(x1-x0)
        rp_y = .68*np.cos(p*2*np.pi*3)
        rp_z = .68*np.sin(p*2*np.pi*3)
        cp = (phase - shift) % 1
        frames.append(go.Frame(
            name=str(k),
            data=[
                go.Scatter3d(x=rp_x, y=rp_y, z=rp_z),
                go.Scatter3d(x=x1-cp*(x1-x0), y=blue_y, z=blue_z)
            ],
            traces=[red_idx, blue_idx]
        ))
    fig.frames = frames

    annotations = []
    if q_kw is not None:
        annotations.append(dict(
            text=f"بار حرارتی محاسبه‌شده: {q_kw:,.2f} kW",
            x=.02, y=.98, xref="paper", yref="paper", showarrow=False,
            font=dict(size=12, color="#E7F1F7"),
            bgcolor="rgba(8,22,36,.72)", borderpad=6
        ))

    fig.update_layout(
        height=height, margin=dict(l=0, r=0, t=35, b=0),
        paper_bgcolor="#071522", plot_bgcolor="#071522",
        font=dict(family="Tahoma, Arial", color="#E7F1F7"),
        title=dict(text="مدل سه‌بعدی متحرک مبدل پوسته و لوله", x=.5),
        annotations=annotations,
        legend=dict(orientation="h", yanchor="bottom", y=.01,
                    xanchor="center", x=.5, bgcolor="rgba(7,21,34,.65)"),
        scene=dict(
            bgcolor="#071522",
            xaxis=dict(visible=False, range=[-5.1, 5.1]),
            yaxis=dict(visible=False, range=[-1.8, 1.8]),
            zaxis=dict(visible=False, range=[-1.8, 1.8]),
            aspectmode="manual", aspectratio=dict(x=2.7, y=1, z=1),
            camera=dict(eye=dict(x=1.55, y=1.65, z=1.15))
        ),
        updatemenus=[dict(
            type="buttons", direction="left", x=.5, y=.06, xanchor="center",
            buttons=[
                dict(label="▶ پخش", method="animate", args=[None, {
                    "frame": {"duration": 90, "redraw": True},
                    "transition": {"duration": 0}, "fromcurrent": True,
                    "mode": "immediate"}]),
                dict(label="⏸ توقف", method="animate", args=[[None], {
                    "frame": {"duration": 0, "redraw": False},
                    "transition": {"duration": 0}, "mode": "immediate"}])
            ],
            bgcolor="#123044", bordercolor="#2B718D",
            font=dict(color="#E7F1F7")
        )]
    )

    st.plotly_chart(fig, use_container_width=True,
                    config={"displayModeBar": True, "scrollZoom": True},
                    key="heat_exchanger_3d_animation")
    st.caption(
        "قرمز: جریان گرم در سمت پوسته | آبی: جریان سرد داخل لوله‌ها. "
        "تعداد خطوط لوله از برآورد محاسباتی گرفته و برای نمایش محدود شده است. "
        "این شماتیک مفهومی است؛ طراحی نهایی به هندسه کامل، آرایش لوله‌ها و افت فشار نیاز دارد."
    )
