import numpy as np
import plotly.graph_objects as go
import streamlit as st


def _v(obj, key, default=None):
    return obj.get(key, default) if isinstance(obj, dict) else getattr(obj, key, default)


def _circle(fig, x, radius, color, width=4, name=None, showlegend=False):
    t = np.linspace(0, 2*np.pi, 100)
    fig.add_trace(go.Scatter3d(
        x=np.full_like(t, x), y=radius*np.cos(t), z=radius*np.sin(t),
        mode="lines", line=dict(color=color, width=width),
        name=name, showlegend=showlegend, hoverinfo="skip"
    ))


def _tube_sheet(fig, x, radius, tube_points, color, name):
    # Solid-looking perforated tube sheet: disk plus clearly visible tube holes.
    y = np.linspace(-radius, radius, 30)
    z = np.linspace(-radius, radius, 30)
    Y, Z = np.meshgrid(y, z)
    R = Y**2 + Z**2
    X = np.full_like(Y, x)
    X[R > radius**2] = np.nan
    YY, ZZ = Y.copy(), Z.copy()
    YY[R > radius**2] = np.nan
    ZZ[R > radius**2] = np.nan
    fig.add_trace(go.Surface(
        x=X, y=YY, z=ZZ, surfacecolor=np.zeros_like(X),
        colorscale=[[0, color], [1, color]], showscale=False,
        opacity=0.48, name=name, showlegend=True, hoverinfo="name"
    ))
    for yy, zz in tube_points:
        fig.add_trace(go.Scatter3d(
            x=[x-0.025, x+0.025], y=[yy, yy], z=[zz, zz],
            mode="lines", line=dict(color="#071522", width=7),
            showlegend=False, hoverinfo="skip"
        ))


def _baffle(fig, x, radius, window, label):
    # A clearly visible flat segmental baffle. The missing segment alternates.
    a = np.linspace(-radius, radius, 45)
    Y, Z = np.meshgrid(a, a)
    mask = Y**2 + Z**2 <= radius**2
    if window == "top":
        mask &= Z < 0.48 * radius
    else:
        mask &= Z > -0.48 * radius
    X = np.full_like(Y, x)
    X[~mask] = np.nan
    YY, ZZ = Y.copy(), Z.copy()
    YY[~mask] = np.nan
    ZZ[~mask] = np.nan
    fig.add_trace(go.Surface(
        x=X, y=YY, z=ZZ,
        colorscale=[[0, "#DCA94F"], [1, "#F2CD7B"]],
        showscale=False, opacity=0.88, name=label,
        showlegend=False, hovertemplate=label + "<extra></extra>"
    ))
    # Highlight the segmental window with a bright outline arc.
    t = np.linspace(0, 2*np.pi, 180)
    yy, zz = radius*np.cos(t), radius*np.sin(t)
    keep = zz >= 0.48*radius if window == "top" else zz <= -0.48*radius
    fig.add_trace(go.Scatter3d(
        x=np.full(np.count_nonzero(keep), x), y=yy[keep], z=zz[keep],
        mode="lines", line=dict(color="#FFE3A3", width=5),
        showlegend=False, hoverinfo="skip"
    ))


def _head(fig, xbase, direction, radius, name, color):
    # Domed channel head with visible rim and curved surface.
    u = np.linspace(0, np.pi/2, 24)
    v = np.linspace(0, 2*np.pi, 60)
    U, V = np.meshgrid(u, v)
    X = xbase + direction*0.72*np.cos(U)
    R = radius*np.sin(U)
    Y, Z = R*np.cos(V), R*np.sin(V)
    fig.add_trace(go.Surface(
        x=X, y=Y, z=Z, colorscale=[[0, color], [1, color]],
        showscale=False, opacity=0.78, name=name,
        showlegend=True, hoverinfo="name"
    ))
    _circle(fig, xbase, radius, "#DCE8F0", 5, name + " لبه", False)


def render_animated_exchanger(result=None, inputs=None, height=780, **kwargs):
    """Readable conceptual 3D cutaway with identifiable shell-and-tube components."""
    if result is None:
        result = st.session_state.get("last_heat_exchanger_result", {})
    if inputs is None:
        inputs = st.session_state.get("last_heat_exchanger_inputs", {})

    raw_count = _v(result, "tube_count", 19) or 19
    try:
        count = max(7, min(int(raw_count), 37))
    except (TypeError, ValueError):
        count = 19
    q = _v(result, "design_heat_W", None)
    q_kw = float(q)/1000 if q is not None else None

    x0, x1, r = -3.6, 3.6, 1.0
    fig = go.Figure()

    # Open-cut shell: only the lower/rear 58% is shown, leaving the internals exposed.
    theta = np.linspace(-0.95*np.pi, 0.95*np.pi, 70)
    xx = np.linspace(x0, x1, 40)
    T, X = np.meshgrid(theta, xx)
    Y, Z = r*np.cos(T), r*np.sin(T)
    fig.add_trace(go.Surface(
        x=X, y=Y, z=Z, colorscale=[[0, "#7895AA"], [1, "#B7C8D4"]],
        showscale=False, opacity=0.16, name="پوسته (بخش برش‌خورده)",
        showlegend=True, hoverinfo="name"
    ))
    # Longitudinal cut edges make it obvious that the shell is intentionally opened.
    for ang in (-0.95*np.pi, 0.95*np.pi):
        fig.add_trace(go.Scatter3d(
            x=xx, y=np.full_like(xx, r*np.cos(ang)),
            z=np.full_like(xx, r*np.sin(ang)), mode="lines",
            line=dict(color="#D4E0E8", width=5), showlegend=False,
            hoverinfo="skip"
        ))

    # Hexagonal tube layout.
    pts = []
    pitch = 0.22
    for row in range(-5, 6):
        for col in range(-5, 6):
            yy = col*pitch + (pitch/2 if row % 2 else 0)
            zz = row*pitch*0.866
            if yy*yy + zz*zz < 0.68**2:
                pts.append((yy, zz))
    pts.sort(key=lambda p: p[0]**2+p[1]**2)
    pts = pts[:count]

    # Baffles first, so the tubes sit visibly in front of them.
    baffle_positions = [-2.55, -1.28, 0.0, 1.28, 2.55]
    for i, bx in enumerate(baffle_positions):
        _baffle(fig, bx, 0.91, "top" if i % 2 == 0 else "bottom",
                f"بافل سگمنتال {i+1}")

    # Tube bundle: alternating blue shades, individually distinguishable.
    for i, (yy, zz) in enumerate(pts):
        fig.add_trace(go.Scatter3d(
            x=[x0-0.05, x1+0.05], y=[yy, yy], z=[zz, zz],
            mode="lines", line=dict(color="#36B9F0" if i % 2 == 0 else "#8ADFFF", width=5),
            name="لوله‌های انتقال حرارت" if i == 0 else None,
            showlegend=(i == 0), hoverinfo="skip"
        ))

    # Perforated tube sheets and their outer rims.
    _tube_sheet(fig, x0, 0.92, pts, "#D5B477", "تیوب‌شیت جلو")
    _tube_sheet(fig, x1, 0.92, pts, "#D5B477", "تیوب‌شیت عقب")
    _circle(fig, x0, 1.08, "#E2EAF0", 7, "فلنج جلویی", True)
    _circle(fig, x1, 1.08, "#E2EAF0", 7, "فلنج عقبی", True)

    # Front and rear channel heads, intentionally colored differently from shell.
    _head(fig, x0-0.12, -1, 0.92, "هد جلو / کانال لوله", "#3E718D")
    _head(fig, x1+0.12, 1, 0.92, "هد عقب", "#527F99")

    # Front channel pass partition.
    fig.add_trace(go.Scatter3d(
        x=[x0-0.18, x0-0.18], y=[-0.78, 0.78], z=[0, 0],
        mode="lines", line=dict(color="#F6D27C", width=8),
        name="صفحه جداکننده پاس‌ها", showlegend=True, hoverinfo="name"
    ))

    # Shell nozzles: vertical stubs with flange lips.
    for nx, nz, label in ((-2.75, 1.02, "نازل ورودی پوسته"),
                          (2.75, -1.02, "نازل خروجی پوسته")):
        fig.add_trace(go.Scatter3d(
            x=[nx, nx], y=[0, 0], z=[nz, nz+0.68],
            mode="lines", line=dict(color="#E88958", width=13),
            name=label, showlegend=True, hoverinfo="name"
        ))
        _circle(fig, nx, 0.16, "#F0D5C1", 4, None, False)

    # Tube-side nozzles on the front channel head.
    for ny, label in ((-0.43, "نازل ورودی سمت لوله"),
                      (0.43, "نازل خروجی سمت لوله")):
        fig.add_trace(go.Scatter3d(
            x=[x0-0.92, x0-1.42], y=[ny, ny], z=[0, 0],
            mode="lines", line=dict(color="#45C5F4", width=13),
            name=label, showlegend=True, hoverinfo="name"
        ))

    # Direct 3D labels, positioned outside the equipment silhouette.
    labels = [
        (0.0, -1.28, 1.42, "پوسته"),
        (-1.35, -0.95, 1.18, "بافل‌ها"),
        (0.25, 0.10, 0.82, "دسته لوله"),
        (-4.65, 0.0, 1.35, "هد جلو"),
        (4.45, 0.0, 1.35, "هد عقب"),
        (-2.85, 1.35, 1.35, "نازل پوسته"),
    ]
    for lx, ly, lz, txt in labels:
        fig.add_trace(go.Scatter3d(
            x=[lx], y=[ly], z=[lz], mode="text",
            text=[txt], textfont=dict(size=12, color="#FFFFFF"),
            showlegend=False, hoverinfo="skip"
        ))

    # Animated flow particles. Red: shell side; blue: tube side.
    particle_red = len(fig.data)
    fig.add_trace(go.Scatter3d(
        x=[], y=[], z=[], mode="markers",
        marker=dict(size=6, color="#FF684F", line=dict(width=1, color="#FFE0D8")),
        name="جریان گرم سمت پوسته"
    ))
    particle_blue = len(fig.data)
    fig.add_trace(go.Scatter3d(
        x=[], y=[], z=[], mode="markers",
        marker=dict(size=5, color="#55D0FF", line=dict(width=1, color="#E1F8FF")),
        name="جریان سرد داخل لوله"
    ))

    frames = []
    for k in range(28):
        rx, ry, rz = [], [], []
        for j in range(10):
            px = x0 + ((j*0.77 + k*0.20) % (x1-x0))
            angle = 0.35 + 0.45*np.sin(k*2*np.pi/28 + j*0.8)
            rx.append(px)
            ry.append(0.72*np.cos(angle))
            rz.append(0.72*np.sin(angle))
        bx, by, bz = [], [], []
        for j, (yy, zz) in enumerate(pts[:12]):
            bx.append(x0 + ((j*0.53 + k*0.25) % (x1-x0)))
            by.append(yy)
            bz.append(zz)
        frames.append(go.Frame(
            name=str(k),
            data=[
                go.Scatter3d(x=rx, y=ry, z=rz, mode="markers",
                    marker=dict(size=6, color="#FF684F")),
                go.Scatter3d(x=bx, y=by, z=bz, mode="markers",
                    marker=dict(size=5, color="#55D0FF"))
            ],
            traces=[particle_red, particle_blue]
        ))
    fig.frames = frames

    title = "مبدل پوسته و لوله | نمای برشی با اجزای مشخص"
    if q_kw is not None:
        title += f" | بار حرارتی: {q_kw:.2f} kW"

    fig.update_layout(
        title=dict(text=title, font=dict(size=17, color="#F1F6FA")),
        template="plotly_dark", height=height,
        paper_bgcolor="#071522", plot_bgcolor="#071522",
        font=dict(family="Vazirmatn, Arial", color="#DCE7EF", size=11),
        margin=dict(l=0, r=0, t=55, b=5),
        legend=dict(orientation="h", y=-0.03, x=0.5, xanchor="center",
                    bgcolor="rgba(7,21,34,.78)", font=dict(size=10)),
        scene=dict(
            bgcolor="#071522",
            xaxis=dict(visible=False, range=[-5.5, 5.5]),
            yaxis=dict(visible=False, range=[-1.8, 1.8]),
            zaxis=dict(visible=False, range=[-1.8, 2.0]),
            aspectmode="manual", aspectratio=dict(x=3.1, y=1.2, z=1.2),
            camera=dict(eye=dict(x=1.45, y=1.65, z=1.18))
        ),
        updatemenus=[dict(
            type="buttons", direction="left", x=0.5, y=0.04, xanchor="center",
            buttons=[
                dict(label="▶ پخش جریان", method="animate", args=[None, {
                    "frame": {"duration": 120, "redraw": True},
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
        key="heat_exchanger_3d_animation_v2"
    )
    st.caption(
        "راهنمای رنگ: آبی = مسیر سمت لوله؛ قرمز = ذرات مفهومی سمت پوسته؛ طلایی = بافل و تیوب‌شیت. "
        "هدها، فلنج‌ها و نازل‌ها جداگانه مشخص شده‌اند. مدل برای توضیح مفهومی است، نه نقشه ساخت یا تأیید TEMA."
    )
