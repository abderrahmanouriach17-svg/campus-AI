"""Style chaud et minimal, avec une grille de points qui réagit à la souris."""
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Newsreader:wght@500&display=swap');
.stApp { background: #FAF6F0; }
[data-testid="stAppViewContainer"], [data-testid="stHeader"],
[data-testid="stBottom"] > div { background: transparent; }
#fond { position: fixed; inset: 0; pointer-events: none; z-index: 0; }
[data-testid="stMain"], [data-testid="stSidebar"] { position: relative; z-index: 1; }
.block-container { max-width: 720px; padding-top: 3.5rem; }
.stApp h1 { font-family: 'Newsreader', Georgia, serif; font-weight: 500;
            font-size: 2.2rem; line-height: 1.15; margin-top: 2rem; }
[data-testid="stSidebar"] { border-right: 1px solid #E5DACB; }
[data-testid="stChatMessage"] { background: transparent; }
[data-testid="stChatMessage"]:has([aria-label="Chat message from user"]) {
            background: #F1EAE0; border-radius: 14px; }
.stButton button, [data-testid="stPopover"] button {
            border-radius: 10px; border-color: #E0D3C1; background: #FFFDF9; }
.stButton button:hover, [data-testid="stPopover"] button:hover { border-color: #4A52C9; }
[data-testid="stSidebar"] .stButton button { background: transparent; }
[data-testid="stForm"] { background: #FFFDF9; border-color: #E5DACB; border-radius: 14px; }
[data-testid="stTextInput"] div[data-baseweb] { background: #F6F0E7; }
[class*="st-key-q"] button { min-height: 4.5rem; justify-content: flex-start;
            text-align: left; padding: .8rem 1rem; }
[class*="st-key-q"] button > div { justify-content: flex-start; }
[data-testid="stSidebar"] button[kind="tertiary"],
[data-testid="stSidebar"] button[kind="tertiary"] > div {
            justify-content: flex-start; text-align: left; }
/* icône de partage seule, sans la petite flèche */
[data-testid="stPopover"] button > div > div:last-child:not(:first-child),
[data-testid="stPopover"] button > div + div { display: none; }
[data-testid^="stChatMessageAvatar"] { display: none; }
</style>
"""

JS = """
<script>
(() => {
  if (document.getElementById('fond')) return;
  const c = document.createElement('canvas');
  c.id = 'fond';
  document.querySelector('.stApp').prepend(c);
  const g = c.getContext('2d'), m = {x: -999, y: -999};
  function draw() {
    c.width = innerWidth; c.height = innerHeight;
    for (let x = 14; x < c.width; x += 28)
      for (let y = 14; y < c.height; y += 28) {
        const n = Math.max(0, 1 - Math.hypot(x - m.x, y - m.y) / 150);
        g.fillStyle = n ? `rgba(74,82,201,${.18 + n * .5})` : '#E6DBCB';
        g.beginPath(); g.arc(x, y, 1.2 + n * 2, 0, 7); g.fill();
      }
  }
  addEventListener('resize', draw);
  addEventListener('pointermove', e => { m.x = e.clientX; m.y = e.clientY;
                                         requestAnimationFrame(draw); });
  draw();
})();
</script>
"""


def apply_theme():
    st.html(CSS)
    st.html(JS, unsafe_allow_javascript=True)
