"""Style chaud et minimal, avec une grille de points qui réagit à la souris."""
import streamlit as st

CSS = r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Young+Serif&display=swap');
.stApp { background: #FAF6F0; }
[data-testid="stAppViewContainer"], [data-testid="stHeader"],
[data-testid="stBottom"] > div { background: transparent; }
#fond { position: fixed; inset: 0; pointer-events: none; z-index: 0; }
[data-testid="stMain"], [data-testid="stSidebar"] { position: relative; z-index: 1; }
.block-container { max-width: 720px; padding-top: 3.5rem; }
.stApp h1 { font-family: 'Young Serif', Georgia, serif; font-weight: 400;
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
/* pas d'écran grisé pendant que l'app travaille */
[data-stale="true"], .stElementContainer[data-stale="true"] {
    opacity: 1 !important; transition: none !important; }

/* pouces : vert si j'aime, rouge sinon */
[data-testid="stFeedback"] button[aria-label="Thumbs up"][aria-checked="true"] {
    background: #DCF3E2 !important; color: #15803D !important; }
[data-testid="stFeedback"] button[aria-label="Thumbs down"][aria-checked="true"] {
    background: #FBE1DF !important; color: #C62828 !important; }
[data-testid="stFeedback"] button[aria-checked="true"] span { color: inherit !important; }

/* phrase de réflexion */
.thinking { font-weight: 500; display: inline-block;
    background: linear-gradient(90deg, #1F1A17 35%, #B5A999 50%, #1F1A17 65%);
    background-size: 220% 100%; -webkit-background-clip: text; background-clip: text;
    color: transparent; animation: shine 1.6s linear infinite; }
@keyframes shine { from { background-position: 120% 0; } to { background-position: -100% 0; } }

/* accueil */
.hello { text-align: center; margin: 1rem 0 2rem; }
.hello .name { font-family: 'Young Serif', Georgia, serif; font-size: clamp(2.2rem, 6vw, 3.4rem);
    line-height: 1.15; color: #2B2420; }
.hello .name span { color: #4A52C9; }
.hello .sub { color: #7A6E62; font-size: 1.1rem; margin-top: .6rem; }

/* page de connexion */
.hero { text-align: center; margin-bottom: 1.2rem; }
.hero .badge { display: inline-block; padding: .3rem .9rem; border-radius: 99px;
    background: #ECEBFA; color: #4A52C9; font-weight: 600; font-size: .85rem; }
.hero .title { font-family: 'Young Serif', Georgia, serif; font-size: clamp(1.9rem, 5vw, 2.7rem);
    line-height: 1.2; margin: 1rem 0 .5rem; }
.hero .sub { color: #7A6E62; }
.st-key-auth { max-width: 460px; margin: 0 auto; background: #FFFDF9; border: 1px solid #E5DACB;
    border-radius: 22px; padding: 1.4rem; box-shadow: 0 18px 50px rgba(74,60,40,.10); }
.st-key-auth [data-testid="stForm"] { border: 0; padding: .5rem 0 0; }
.st-key-auth [data-baseweb="tab-list"] { justify-content: center; gap: 2rem; }
.st-key-auth button[kind="primaryFormSubmit"] { border-radius: 12px; min-height: 3rem; }

/* boutons icônes à côté de la barre d'écriture */
.st-key-tool_quiz button, .st-key-tool_plan button {
    width: 2.8rem; height: 2.8rem; min-height: 2.8rem; padding: 0; border-radius: 50%; }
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
