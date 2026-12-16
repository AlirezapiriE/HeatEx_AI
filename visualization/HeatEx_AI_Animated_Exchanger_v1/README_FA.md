# HeatEx AI – Animated Exchanger v1

1. Copy `visualization/animated_exchanger.py` into `D:\HeatEx_AI\visualization\animated_exchanger.py`.
2. Open `D:\HeatEx_AI\app.py` in VS Code.
3. Add this import near the other imports:
   `from visualization.animated_exchanger import render_animated_exchanger`
4. In the dashboard page, where you want the animation to appear, add:
   `render_animated_exchanger()`
5. Save `app.py`. Streamlit should refresh automatically. If not, refresh the browser.

This is a conceptual animation only. It does not represent live measured temperatures, pressures, or calculated flow rates.
