import streamlit as st
import streamlit.components.v1 as components

def render_animated_exchanger(height: int = 430):
    """Render a lightweight, offline animated shell-and-tube exchanger visual."""
    html = r"""
    <!doctype html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
      * { box-sizing: border-box; }
      html, body { margin:0; padding:0; background:transparent; overflow:hidden;
        font-family:Arial,sans-serif; color:#e8f2f7; }
      .stage {
        height:410px; width:100%; position:relative; overflow:hidden; border-radius:20px;
        background:
          radial-gradient(ellipse at 50% 48%, rgba(19,111,125,.22), transparent 58%),
          linear-gradient(135deg,#0b1421 0%,#101e2d 52%,#0a1420 100%);
        border:1px solid rgba(76,190,195,.25);
      }
      .grid {
        position:absolute; inset:0; opacity:.17;
        background-image:linear-gradient(rgba(120,190,200,.18) 1px,transparent 1px),
                         linear-gradient(90deg,rgba(120,190,200,.18) 1px,transparent 1px);
        background-size:32px 32px;
        mask-image:linear-gradient(to bottom,transparent,#000 18%,#000 85%,transparent);
      }
      .eyebrow { position:absolute; top:18px; left:22px; color:#8ca9b9; font-size:11px;
        letter-spacing:2px; text-transform:uppercase; }
      .title { position:absolute; top:37px; left:22px; font-size:19px; font-weight:700; }
      .sub { position:absolute; top:64px; left:22px; color:#8ca9b9; font-size:11px; }
      .unit { position:absolute; left:50%; top:53%; width:min(76%,620px); height:180px;
        transform:translate(-50%,-50%); }
      .shell {
        position:absolute; left:6%; top:35px; width:88%; height:104px; border-radius:52px;
        background:linear-gradient(180deg,#526b7b 0%,#263d4e 20%,#132838 55%,#0c1b29 80%,#526b7b 100%);
        border:2px solid #7693a2; box-shadow:0 18px 34px rgba(0,0,0,.55), inset 0 4px 8px #8da6b1;
        overflow:hidden;
      }
      .shell:before {
        content:""; position:absolute; inset:12px 4%; border-radius:45px;
        border:1px solid rgba(180,220,225,.35); box-shadow:inset 0 0 18px rgba(0,0,0,.8);
      }
      .cut { position:absolute; left:13%; top:35px; width:74%; height:104px;
        background:linear-gradient(90deg,rgba(8,19,29,.92),rgba(9,26,38,.78));
        clip-path:polygon(0 0,100% 0,100% 100%,0 100%,8% 50%);
        border-top:1px solid rgba(135,191,202,.55); border-bottom:1px solid rgba(135,191,202,.55);
      }
      .tube { position:absolute; left:17%; width:66%; height:7px; border-radius:8px;
        background:linear-gradient(180deg,#b7d5d8,#527e8d 45%,#203f50);
        box-shadow:0 1px 5px rgba(0,0,0,.8); }
      .tube:nth-child(1){top:48px}.tube:nth-child(2){top:67px}.tube:nth-child(3){top:86px}
      .tube:nth-child(4){top:105px}.tube:nth-child(5){top:124px}
      .flow { position:absolute; height:3px; width:34%; border-radius:4px; top:2px; left:-38%;
        background:repeating-linear-gradient(90deg,transparent 0 10px,#ffb18a 10px 16px,transparent 16px 25px);
        filter:drop-shadow(0 0 5px #ff5b36); animation:hot 3.2s linear infinite; }
      .flow.cold { background:repeating-linear-gradient(90deg,transparent 0 10px,#a6f2ff 10px 16px,transparent 16px 25px);
        filter:drop-shadow(0 0 5px #22c9ff); animation:cold 3.8s linear infinite; }
      @keyframes hot { from{transform:translateX(0)} to{transform:translateX(390%)} }
      @keyframes cold { from{transform:translateX(390%)} to{transform:translateX(0)} }
      .head { position:absolute; top:29px; width:42px; height:116px; border-radius:14px;
        background:linear-gradient(90deg,#819aa7,#314b5d,#172c3c); border:2px solid #8aa7b4;
        box-shadow:0 8px 18px #0008; }
      .head.left{left:0}.head.right{right:0}
      .nozzle { position:absolute; width:34px; height:20px; border-radius:5px;
        background:linear-gradient(180deg,#738d9b,#243d4e); border:1px solid #91aab4; }
      .nozzle.left{left:3%; top:9px}.nozzle.right{right:3%; bottom:9px}
      .hot-label,.cold-label { position:absolute; font-size:11px; font-weight:bold; letter-spacing:.5px; }
      .hot-label { left:9%; top:155px; color:#ff986f; }
      .cold-label { right:9%; top:155px; color:#71dcff; }
      .hot-arrow,.cold-arrow { display:inline-block; font-size:18px; vertical-align:middle; }
      .hot-arrow { animation:nudgeR 1s ease-in-out infinite alternate; }
      .cold-arrow { animation:nudgeL 1s ease-in-out infinite alternate; }
      @keyframes nudgeR {to{transform:translateX(7px)}} @keyframes nudgeL {to{transform:translateX(-7px)}}
      .legend { position:absolute; bottom:17px; left:22px; display:flex; gap:18px; font-size:10px; color:#9ab1bf; }
      .dot { display:inline-block; width:7px; height:7px; border-radius:50%; margin-right:6px; }
      .dot.red{background:#ff704b;box-shadow:0 0 8px #ff704b}.dot.blue{background:#39cfff;box-shadow:0 0 8px #39cfff}
      .status { position:absolute; bottom:16px; right:22px; color:#6ee0bd; font-size:10px; letter-spacing:1px; }
      .pulse { display:inline-block; width:6px;height:6px;border-radius:50%;background:#61e5b7;margin-right:7px;
        animation:pulse 1.2s infinite; }
      @keyframes pulse {50%{opacity:.25;box-shadow:0 0 0 5px #61e5b722}}
      @media(max-width:520px){.unit{width:94%;transform:translate(-50%,-50%) scale(.88)}.title{font-size:16px}}
      @media(prefers-reduced-motion:reduce){.flow,.hot-arrow,.cold-arrow,.pulse{animation:none}}
    </style>
    </head>
    <body>
      <div class="stage">
        <div class="grid"></div>
        <div class="eyebrow">THERMAL SYSTEM / LIVE VISUAL</div>
        <div class="title">Shell &amp; Tube Heat Exchanger</div>
        <div class="sub">Counter-current flow • Animated concept view</div>
        <div class="unit">
          <div class="head left"></div><div class="head right"></div>
          <div class="nozzle left"></div><div class="nozzle right"></div>
          <div class="shell"></div>
          <div class="cut">
            <div class="tube"><div class="flow"></div></div>
            <div class="tube"><div class="flow cold"></div></div>
            <div class="tube"><div class="flow"></div></div>
            <div class="tube"><div class="flow cold"></div></div>
            <div class="tube"><div class="flow"></div></div>
          </div>
          <div class="hot-label"><span class="hot-arrow">→</span> HOT STREAM</div>
          <div class="cold-label">COLD STREAM <span class="cold-arrow">←</span></div>
        </div>
        <div class="legend">
          <span><i class="dot red"></i>Hot fluid</span>
          <span><i class="dot blue"></i>Cold fluid</span>
        </div>
        <div class="status"><i class="pulse"></i>ANIMATION ACTIVE</div>
      </div>
    </body>
    </html>
    """
    components.html(html, height=height, scrolling=False)
