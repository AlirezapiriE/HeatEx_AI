"""
HeatEx AI - Conceptual 3D shell-and-tube exchanger.
Detailed cutaway model: shell, segmental baffles, tube bundle, tube sheets,
front/rear channel heads, flanges, nozzles and animated flow markers.

This is a visualization module, not a mechanical-design or code-compliance model.
"""
import math
import numpy as np
import plotly.graph_objects as go
import streamlit as st


def _get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _cylinder_x(fig, x0, x1, radius, color, width=3, dash="solid", opacity=1.0, name=None):
    t = np.linspace(0, 2 * np.pi, 80)
    y = radius * np.cos(t)
    z = radius * np.sin(t)
    for x in (x0, x1):
        fig.add_trace(go.Scatter3d(
            x=np.full_like(t, x), y=y, z=z, mode="lines",
            line=dict(color=color, width=width, dash=dash),
            opacity=opacity, name=name, showlegend=False, hoverinfo="skip"
        ))
    for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        fig.add_trace(go.Scatter3d(
            x=[x0, x1],
            y=[radius * np.cos(a), radius * np.cos(a)],
            z=[radius * np.sin(a), radius * np.sin(a)],
            mode="lines", line=dict(color=color, width=max(1, width - 1)),
            opacity=opacity, showlegend=False, hoverinfo="skip"
        ))


def _ring_x(fig, x, outer_r, inner_r, color, name):
    t = np.linspace(0, 2 * np.pi, 100)
    for r, w in ((outer_r, 5), (inner_r, 3)):
        fig.add_trace(go.Scatter3d(
            x=np.full_like(t, x), y=r*np.cos(t), z=r*np.sin(t),
            mode="lines", line=dict(color=color, width=w),
            name=name if r == outer_r else None,
            showlegend=(r == outer_r), hoverinfo="skip"
        ))


def _ellipsoid_head(fig, x_center, x_radius, shell_radius, color, name, direction=1):
    # Half-ellipsoid dome facing outward from the channel/tube sheet.
    u = np.linspace(0, np.pi / 2, 18)
    v = np.linspace(0, 2*np.pi, 48)
    U, V = np.meshgrid(u, v)
    X = x_center + direction * x_radius * np.cos(U)
    R = shell_radius * np.sin(U)
    Y = R * np.cos(V)
    Z = R * np.sin(V)
    fig.add_trace(go.Surface(
        x=X, y=Y, z=Z, colorscale=[[0, color], [1, color]],
        showscale=False, opacity=0.34, name=name,
        showlegend=True, hoverinfo="skip"
    ))


def _segmental_baffle(fig, x, radius, window_side, color="#D5A85B"):
    # Thin perforated-looking segmental plate. A segment window is left open
    # on alternating sides to indicate shell-side cross-flow.
    ys = np.linspace(-radius, radius, 25)
    zs = np.linspace(-radius, radius, 25)
    Y, Z = np.meshgrid(ys, zs)
    mask = Y**2 + Z**2 <= radius**2
    if window_side == "top":
        mask &= Z < radius * 0.43
    else:
        mask &= Z > -radius * 0.43
    X = np.full_like(Y, x)
    X[~mask] = np.nan
    Y[~mask] = np.nan
    Z[~mask] = np.nan
    fig.add_trace(go.Surface(
        x=X, y=Y, z=Z, colorscale=[[0, color], [1, color]],
        showscale=False, opacity=0.48, name="بافل سگمنتال",
        showlegend=False, hoverinfo="skip"
    ))
    # Baffle edge arc for clarity.
    t = np.linspace(0, 2*np.pi, 120)
    yy, zz = radius*np.cos(t), radius*np.sin(t)
    keep = (zz < radius*0.43) if window_side == "top" else (zz > -radius*0.43)
    fig.add_trace(go.Scatter3d(
        x=np.full(np.count_nonzero(keep), x), y=yy[keep], z=zz[keep],
        mode="lines", line=dict(color=color, width=3),
        showlegend=False, hoverinfo="skip"
    ))


def render_animated_exchanger(result=None, inputs=None, height=760, **kwargs):
    """Render a rotatable conceptual 3D cutaway of a shell-and-tube exchanger."""
    if result is None:
        result = st.session_state.get("last_heat_exchanger_result", {})
    if inputs is None:
        inputs = st.session_state.get("last_heat_exchanger_inputs", {})

    tube_count_raw = _get(result, "tube_count", 19) or 19
    try:
        tube_count = max(7, min(int(tube_count_raw), 37))
    except (TypeError, ValueError):
        tube_count = 19
    q_w = _get(result, "design_heat_W", None)
    try:
        q_kw = float(q_w) / 1000 if q_w is not None else None
    except (TypeError, ValueError):
        q_kw = None

    shell_r = 1.0
    x0, x1 = -3.8, 3.8
    fig = go.Figure()

    # Semi-transparent shell with a deliberately opened cutaway sector.
    theta = np.linspace(0, 2*np.pi, 80)
    xs = np.linspace(x0, x1, 35)
    T, X = np.meshgrid(theta, xs)
    Y, Z = shell_r*np.cos(T), shell_r*np.sin(T)
    # Open upper-front quadrant to expose baffles and tube bundle.
    cut = (Z > 0.22) & (Y < 0.35)
    Xs, Ys, Zs = X.copy(), Y.copy(), Z.copy()
    Xs[cut] = np.nan
    Ys[cut] = np.nan
    Zs[cut] = np.nan
    fig.add_trace(go.Surface(
        x=Xs, y=Ys, z=Zs,
        colorscale=[[0, "#7893A8"], [1, "#B7C8D4"]],
        showscale=False, opacity=0.17, name="پوسته استوانه‌ای",
        showlegend=True, hovertemplate="پوسته مبدل<extra></extra>"
    ))
    _cylinder_x(fig, x0, x1, shell_r, "#AFC2D0", width=3, opacity=0.85,
                name="لبه‌های پوسته")

    # Tube-sheet plates at both ends.
    for xx, label in ((x0, "تیوب‌شیت ورودی"), (x1, "تیوب‌شیت خروجی")):
        t = np.linspace(0, 2*np.pi, 80)
        fig.add_trace(go.Scatter3d(
            x=np.full_like(t, xx), y=0.91*np.cos(t), z=0.91*np.sin(t),
            mode="lines", line=dict(color="#E5C58A", width=7),
            name=label, showlegend=True, hoverinfo="skip"
        ))

    # Segmental baffles at alternating orientations.
    baffle_xs = [-2.65, -1.35, -0.05, 1.25, 2.55]
    for i, xx in enumerate(baffle_xs):
        _segmental_baffle(fig, xx, 0.91, "top" if i % 2 == 0 else "bottom")

    # Hexagonal tube bundle layout, centered and kept inside the shell.
    candidates = []
    spacing = 0.235
    for row in range(-5, 6):
        for col in range(-5, 6):
            yy = col * spacing + (spacing/2 if row % 2 else 0)
            zz = row * spacing * 0.866
            if yy*yy + zz*zz <= 0.62**2:
                candidates.append((yy, zz))
    candidates.sort(key=lambda p: p[0]**2 + p[1]**2)
    tube_points = candidates[:tube_count]
    if len(tube_points) < 7:
        tube_points = [(0, 0), (.25, 0), (-.25, 0), (.125, .22),
                       (-.125, .22), (.125, -.22), (-.125, -.22)]

    for i, (yy, zz) in enumerate(tube_points):
        color = "#54BCEB" if i % 2 == 0 else "#72D0F5"
        fig.add_trace(go.Scatter3d(
            x=[x0-0.08, x1+0.08], y=[yy, yy], z=[zz, zz],
            mode="lines", line=dict(color=color, width=5),
            name="دسته لوله‌ها" if i == 0 else None,
            showlegend=(i == 0), hoverinfo="skip"
        ))

    # Front and rear channel heads / bonnets, with flanges and covers.
    _ring_x(fig, x0-0.12, 1.08, 0.91, "#D7E0E8", "فلنج تیوب‌شیت")
    _ring_x(fig, x1+0.12, 1.08, 0.91, "#D7E0E8", "فلنج انتهایی")
    _ellipsoid_head(fig, x0-0.18, 0.72, 0.91, "#7895AA",
                    "هد جلو / کانال ورودی", direction=-1)
    _ellipsoid_head(fig, x1+0.18, 0.72, 0.91, "#7895AA",
                    "هد عقب", direction=1)

    # Channel cover partition line: indicates a two-pass tube-side arrangement.
    fig.add_trace(go.Scatter3d(
        x=[x0-0.20, x0-0.20], y=[-0.78, 0.78], z=[0, 0],
        mode="lines", line=dict(color="#F0C66E", width=7, dash="dash"),
        name="صفحه جداکننده پاس‌ها", showlegend=True, hoverinfo="skip"
    ))

    # Shell-side inlet/outlet nozzles, positioned on opposite sides.
    for xx, zz, label, color in [
        (x0+0.65, 1.12, "نازل ورودی پوسته", "#E87955"),
        (x1-0.65, -1.12, "نازل خروجی پوسته", "#E87955"),
    ]:
        fig.add_trace(go.Scatter3d(
            x=[xx, xx], y=[0, 0], z=[zz, zz+0.62],
            mode="lines", line=dict(color=color, width=13),
            name=label, showlegend=True, hoverinfo="name"
        ))
        fig.add_trace(go.Scatter3d(
            x=[xx-0.17, xx+0.17, xx+0.17, xx-0.17, xx-0.17],
            y=[-0.17, -0.17, 0.17, 0.17, -0.17],
            z=[zz+0.58]*5, mode="lines",
            line=dict(color="#D9E4EC", width=3),
            showlegend=False, hoverinfo="skip"
        ))

    # Tube-side channel nozzles at the front head.
    for yy, label in ((-0.48, "نازل ورودی سمت لوله"), (0.48, "نازل خروجی سمت لوله")):
        fig.add_trace(go.Scatter3d(
            x=[x0-0.95, x0-1.35], y=[yy, yy], z=[0, 0],
            mode="lines", line=dict(color="#4DB6E8", width=12),
            name=label, showlegend=True, hoverinfo="name"
        ))

    # Animated conceptual flow markers: red shell-side, blue tube-side.
    frames = []
    nframes = 24
    for k in range(nframes):
        phase = 2*np.pi*k/nframes
        red_x, red_y, red_z = [], [], []
        for j in range(9):
            xx = x0 + ((j*0.91 + (k*0.22)) % (x1-x0))
            angle = 0.8 + 0.32*np.sin(phase + j)
            red_x.append(xx)
            red_y.append(0.70*np.cos(angle))
            red_z.append(0.70*np.sin(angle))
        blue_x, blue_y, blue_z = [], [], []
        for j, (yy, zz) in enumerate(tube_points[:min(12, len(tube_points))]):
            xx = x0 + ((j*0.53 + (k*0.28)) % (x1-x0))
            blue_x.append(xx)
            blue_y.append(yy)
            blue_z.append(zz)
        frames.append(go.Frame(
            name=str(k),
            data=[
                go.Scatter3d(x=red_x, y=red_y, z=red_z, mode="markers",
                    marker=dict(size=5, color="#FF765E", opacity=0.95),
                    name="جریان گرم سمت پوسته"),
                go.Scatter3d(x=blue_x, y=blue_y, z=blue_z, mode="markers",
                    marker=dict(size=4, color="#55C9FF", opacity=0.95),
                    name="جریان سرد داخل لوله")
            ],
            traces=[len(fig.data), len(fig.data)+1]
        ))

    fig.add_trace(go.Scatter3d(
        x=[], y=[], z=[], mode="markers",
        marker=dict(size=5, color="#FF765E"),
        name="ذرات جریان گرم"
    ))
    fig.add_trace(go.Scatter3d(
        x=[], y=[], z=[], mode="markers",
        marker=dict(size=4, color="#55C9FF"),
        name="ذرات جریان سرد"
    ))
    fig.frames = frames

    title = "مدل سه‌بعدی برشی مبدل پوسته و لوله"
    if q_kw is not None:
        title += f" | بار حرارتی محاسبه‌شده: {q_kw:.2f} kW"

    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color="#E7F1F7")),
        template="plotly_dark", height=height,
        paper_bgcolor="#071522", plot_bgcolor="#071522",
        font=dict(family="Vazirmatn, Arial", color="#D7E3EC", size=11),
        margin=dict(l=0, r=0, t=55, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=0.01,
                    xanchor="center", x=0.5, bgcolor="rgba(7,21,34,.7)"),
        scene=dict(
            bgcolor="#071522",
            xaxis=dict(visible=False, range=[-5.6, 5.6]),
            yaxis=dict(visible=False, range=[-1.9, 1.9]),
            zaxis=dict(visible=False, range=[-1.9, 2.0]),
            aspectmode="manual", aspectratio=dict(x=3.0, y=1.15, z=1.15),
            camera=dict(eye=dict(x=1.6, y=1.65, z=1.15))
        ),
        updatemenus=[dict(
            type="buttons", direction="left", x=0.5, y=0.06, xanchor="center",
            buttons=[
                dict(label="▶ پخش", method="animate", args=[None, {
                    "frame": {"duration": 110, "redraw": True},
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
    st.plotly_chart(
        fig, use_container_width=True,
        config={"displayModeBar": True, "scrollZoom": True},
        key="heat_exchanger_3d_animation"
    )
    st.caption(
        "مدل مفهومی برشی: پوسته، بافل‌های سگمنتال متناوب، دسته لوله، تیوب‌شیت، "
        "هدهای جلو و عقب، فلنج‌ها، نازل‌ها و جداکننده پاس نمایش داده شده‌اند. "
        "ابعاد و جزئیات مکانیکی برای نمایش شماتیک‌اند و نقشه ساخت یا طراحی تأییدشده TEMA محسوب نمی‌شوند."
    )
