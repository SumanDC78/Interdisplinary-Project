import os
import json
import requests
import streamlit as st
from datetime import datetime

# Config
API_BASE = os.environ.get("REACT_APP_API_BASE") or os.environ.get("API_BASE") or "http://127.0.0.1:8000"

# Page config with custom theme
st.set_page_config(
    page_title="Fun Learning Activities",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for ultra-bright kid-friendly styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Bubblegum+Sans&family=Fredoka:wght@400;700&display=swap');
    
    /* Animated rainbow background */
    .main {
        background: linear-gradient(45deg, 
            #FF6B9D 0%, 
            #FEC163 20%, 
            #FFE66D 40%, 
            #A8E6CF 60%, 
            #87CEEB 80%, 
            #C77DFF 100%);
        background-size: 400% 400%;
        animation: gradientShift 15s ease infinite;
        padding: 1rem;
    }
    
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    .stApp {
        background: transparent;
    }
    
    /* Super fun header with multiple colors */
    h1 {
        font-family: 'Bubblegum Sans', cursive;
        background: linear-gradient(90deg, #FF006E, #FB5607, #FFBE0B, #8338EC, #3A86FF);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 900;
        text-align: center;
        font-size: 4rem;
        padding: 2rem;
        filter: drop-shadow(4px 4px 8px rgba(0,0,0,0.3));
        animation: bounce 2s ease infinite;
        letter-spacing: 2px;
    }
    
    @keyframes bounce {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-10px); }
    }
    
    h2 {
        font-family: 'Fredoka', sans-serif;
        color: #FF1744;
        font-weight: 800;
        font-size: 2.5rem;
        text-shadow: 3px 3px 6px rgba(0,0,0,0.2);
        text-align: center;
        animation: pulse 2s ease infinite;
    }
    
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.05); }
    }
    
    h3 {
        font-family: 'Fredoka', sans-serif;
        color: #00C853;
        font-weight: 700;
        font-size: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
    }
    
    h4 {
        font-family: 'Fredoka', sans-serif;
        font-weight: 700;
        font-size: 1.5rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.15);
    }
    
    /* Super colorful card containers with animations */
    .result-card {
        background: linear-gradient(135deg, #FFFFFF 0%, #FFF9E6 100%);
        border-radius: 30px;
        padding: 2rem;
        box-shadow: 0 12px 24px rgba(0,0,0,0.3);
        border: 6px solid;
        margin-bottom: 1.5rem;
        transition: all 0.3s ease;
        animation: floatUp 3s ease infinite;
    }
    
    @keyframes floatUp {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    
    .result-card:hover {
        transform: scale(1.03) rotate(1deg);
        box-shadow: 0 16px 32px rgba(0,0,0,0.4);
    }
    
    .math-card { 
        border-color: #FF1744;
        background: linear-gradient(135deg, #FFE5E5 0%, #FFB3C1 100%);
    }
    .evs-card { 
        border-color: #00C853;
        background: linear-gradient(135deg, #E8F5E9 0%, #A5D6A7 100%);
    }
    .english-card { 
        border-color: #2979FF;
        background: linear-gradient(135deg, #E3F2FD 0%, #90CAF9 100%);
    }
    .drawing-card { 
        border-color: #FF6D00;
        background: linear-gradient(135deg, #FFF3E0 0%, #FFCC80 100%);
    }
    
    /* Form styling with super bright colors */
    .stTextArea textarea {
        border: 5px solid #FF1744;
        border-radius: 20px;
        font-size: 18px;
        background: linear-gradient(135deg, #FFFDE7 0%, #FFF9C4 100%);
        padding: 1.5rem;
        font-family: 'Fredoka', sans-serif;
        transition: all 0.3s ease;
    }
    
    .stTextArea textarea:focus {
        border-color: #00C853;
        box-shadow: 0 0 20px rgba(0, 200, 83, 0.5);
        transform: scale(1.02);
    }
    
    /* Mega colorful buttons with animations */
    .stButton button {
        background: linear-gradient(135deg, #FF006E 0%, #FB5607 50%, #FFBE0B 100%);
        color: white;
        border: none;
        border-radius: 30px;
        padding: 1.2rem 2.5rem;
        font-weight: 900;
        font-size: 1.3rem;
        font-family: 'Fredoka', sans-serif;
        transition: all 0.3s ease;
        box-shadow: 0 8px 16px rgba(0,0,0,0.3);
        text-transform: uppercase;
        letter-spacing: 1px;
        animation: shimmer 3s ease infinite;
    }
    
    @keyframes shimmer {
        0% { box-shadow: 0 8px 16px rgba(255, 0, 110, 0.4); }
        50% { box-shadow: 0 8px 16px rgba(255, 190, 11, 0.4); }
        100% { box-shadow: 0 8px 16px rgba(255, 0, 110, 0.4); }
    }
    
    .stButton button:hover {
        transform: scale(1.1) rotate(-3deg);
        box-shadow: 0 12px 24px rgba(0,0,0,0.5);
        background: linear-gradient(135deg, #FFBE0B 0%, #FB5607 50%, #FF006E 100%);
    }
    
    /* Sample sentence buttons - rainbow effect */
    .stButton button[kind="secondary"] {
        background: linear-gradient(135deg, #667EEA 0%, #764BA2 50%, #F093FB 100%);
        color: white;
        border: none;
        font-size: 1rem;
        border-radius: 20px;
        transition: all 0.3s ease;
    }
    
    .stButton button[kind="secondary"]:hover {
        transform: scale(1.08);
        background: linear-gradient(135deg, #F093FB 0%, #764BA2 50%, #667EEA 100%);
    }
    
    /* Selectbox with rainbow borders */
    .stSelectbox {
        background: white;
        border-radius: 20px;
        padding: 0.8rem;
        transition: all 0.3s ease;
    }
    
    .stSelectbox:hover {
        transform: scale(1.02);
    }
    
    .stSelectbox select {
        border: 4px solid #2979FF;
        border-radius: 15px;
        background: linear-gradient(135deg, #E1F5FE 0%, #B3E5FC 100%);
        font-weight: 700;
        color: #01579B;
        font-size: 1.1rem;
        font-family: 'Fredoka', sans-serif;
        padding: 0.5rem;
    }
    
    /* Code blocks with bright gradient background */
    .stCodeBlock {
        background: linear-gradient(135deg, #FFF9C4 0%, #DCEDC8 50%, #B2DFDB 100%);
        border-radius: 20px;
        border: 4px solid #00BFA5;
        padding: 1.5rem;
        box-shadow: 0 8px 16px rgba(0,0,0,0.2);
    }
    
    .stCodeBlock code {
        color: #004D40;
        font-weight: 600;
        font-size: 1rem;
    }
    
    /* Super bright success message */
    .stSuccess {
        background: linear-gradient(135deg, #69F0AE 0%, #00E676 100%);
        border: 5px solid #00C853;
        border-radius: 20px;
        font-weight: 900;
        color: #1B5E20;
        font-size: 1.2rem;
        padding: 1.5rem;
        box-shadow: 0 8px 16px rgba(0,200,83,0.4);
        animation: successPulse 1s ease;
    }
    
    @keyframes successPulse {
        0% { transform: scale(0.9); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
    
    /* Bright error message */
    .stError {
        background: linear-gradient(135deg, #FF8A80 0%, #FF5252 100%);
        border: 5px solid #D50000;
        border-radius: 20px;
        font-weight: 900;
        color: #B71C1C;
        font-size: 1.2rem;
        padding: 1.5rem;
        box-shadow: 0 8px 16px rgba(213,0,0,0.4);
    }
    
    /* Warning message */
    .stWarning {
        background: linear-gradient(135deg, #FFD740 0%, #FFC400 100%);
        border: 5px solid #FF6F00;
        border-radius: 20px;
        font-weight: 900;
        color: #E65100;
        font-size: 1.2rem;
        padding: 1.5rem;
        box-shadow: 0 8px 16px rgba(255,111,0,0.4);
    }
    
    /* Info message */
    .stAlert {
        background: linear-gradient(135deg, #80D8FF 0%, #40C4FF 100%);
        border: 5px solid #0091EA;
        border-radius: 20px;
        font-weight: 900;
        color: #01579B;
        font-size: 1.2rem;
        padding: 1.5rem;
        box-shadow: 0 8px 16px rgba(0,145,234,0.4);
    }
    
    /* Download button - bright green */
    .stDownloadButton button {
        background: linear-gradient(135deg, #69F0AE 0%, #00E676 100%);
        color: white;
        border-radius: 25px;
        font-weight: 900;
        font-size: 1.1rem;
        border: 4px solid #00C853;
        box-shadow: 0 6px 12px rgba(0,200,83,0.4);
    }
    
    .stDownloadButton button:hover {
        transform: scale(1.08) rotate(-2deg);
        background: linear-gradient(135deg, #00E676 0%, #69F0AE 100%);
        box-shadow: 0 8px 16px rgba(0,200,83,0.6);
    }
    
    /* Colorful wavy dividers */
    hr {
        border: none;
        height: 8px;
        background: linear-gradient(90deg, #FF006E, #FB5607, #FFBE0B, #8338EC, #3A86FF);
        border-radius: 10px;
        margin: 2rem 0;
        animation: wave 3s ease infinite;
    }
    
    @keyframes wave {
        0%, 100% { transform: scaleX(1); }
        50% { transform: scaleX(1.1); }
    }
    
    /* Fun labels */
    label {
        font-weight: 800;
        color: #D500F9;
        font-size: 1.2rem;
        font-family: 'Fredoka', sans-serif;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
    }
    
    /* Caption text - very bright */
    .caption {
        color: #6A1B9A;
        font-size: 1.1rem;
        font-weight: 700;
        font-family: 'Fredoka', sans-serif;
    }
    
    /* Form container with glow */
    .stForm {
        background: linear-gradient(135deg, #FFFFFF 0%, #F3E5F5 100%);
        border-radius: 30px;
        padding: 2.5rem;
        box-shadow: 0 12px 24px rgba(0,0,0,0.3);
        border: 6px solid #E040FB;
    }
    
    /* Spinner */
    .stSpinner > div {
        border-top-color: #FF1744 !important;
        border-width: 6px !important;
    }
    
    /* Special header box */
    .header-box {
        background: linear-gradient(135deg, #FF6B9D 0%, #C77DFF 50%, #4EA8DE 100%);
        border-radius: 30px;
        padding: 2rem;
        margin-bottom: 2rem;
        box-shadow: 0 12px 24px rgba(0,0,0,0.3);
        animation: glow 2s ease infinite;
    }
    
    @keyframes glow {
        0%, 100% { box-shadow: 0 12px 24px rgba(255, 107, 157, 0.4); }
        50% { box-shadow: 0 12px 30px rgba(199, 125, 255, 0.6); }
    }
    
    /* Fun section headers */
    .section-header {
        background: linear-gradient(135deg, #FFD54F 0%, #FFA726 100%);
        padding: 1rem;
        border-radius: 20px;
        text-align: center;
        margin: 1rem 0;
        box-shadow: 0 6px 12px rgba(0,0,0,0.2);
        border: 4px solid #FF6F00;
    }
</style>
""", unsafe_allow_html=True)

def pretty_json(v):
    try:
        return json.dumps(v, indent=2, ensure_ascii=False)
    except Exception:
        return str(v)

def make_correction_blob(corrected):
    return json.dumps(corrected, indent=2, ensure_ascii=False)

def download_bytes(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False).encode("utf-8")

# Super fun animated header
st.markdown("""
<div class='header-box'>
    <h1>FUN LEARNING ACTIVITIES</h1>
    <p class='caption' style='text-align: center; font-size: 1.5rem; color: white;'>
        Create Amazing Activities and Learn Together!
    </p>
</div>
""", unsafe_allow_html=True)

# Main form with ultra-colorful styling
with st.form("generate_form"):
    st.markdown("<div class='section-header'><h3 style='color: white; margin: 0;'>Tell Me Your Sentence</h3></div>", unsafe_allow_html=True)
    sentence = st.text_area(
        "Type Your Sentence Here",
        height=120,
        placeholder="Write something fun like 'The cat plays with a ball'...",
        help="Write any sentence and we'll create fun activities!"
    )
    
    st.markdown("<div class='section-header'><h3 style='color: white; margin: 0;'>Choose Your Options</h3></div>", unsafe_allow_html=True)
    cols = st.columns([1,1,1])
    with cols[0]:
        subject = st.selectbox(
            "Pick a Subject",
            ["English", "Kannada", "Math", "EVS"],
            help="What subject do you want?"
        )
    with cols[1]:
        cls = st.selectbox(
            "Pick Your Class",
            ["1","2","3","4","5"],
            help="Which class are you in?"
        )
    with cols[2]:
        st.markdown("<br>", unsafe_allow_html=True)
        submit_gen = st.form_submit_button("✨ CREATE MAGIC ✨", use_container_width=True)

# Sample sentences section with ultra-bright colors
st.markdown("<div class='section-header'><h3 style='color: white; margin: 0;'>Try These Fun Sentences</h3></div>", unsafe_allow_html=True)
st.markdown("<p class='caption' style='text-align: center;'>Click any sentence to see the magic happen!</p>", unsafe_allow_html=True)

sample_sentences = [
    "The crow is drinking water from the pot.",
    "A frog lives in the pond and eats insects.",
    "Ramu goes to school every day.",
    "There are three apples on the plate."
]

ss_cols = st.columns(4)
for i, s in enumerate(sample_sentences):
    if ss_cols[i].button(s, key=f"sample_{i}", use_container_width=True):
        sentence = s
        submit_gen = True

st.markdown("<br>", unsafe_allow_html=True)

# State holders
if "resp" not in st.session_state:
    st.session_state.resp = None
if "error" not in st.session_state:
    st.session_state.error = None
if "mathQ" not in st.session_state:
    st.session_state.mathQ = []
if "evsQ" not in st.session_state:
    st.session_state.evsQ = []
if "engQ" not in st.session_state:
    st.session_state.engQ = []
if "drawPrompt" not in st.session_state:
    st.session_state.drawPrompt = ""

# Generate handler
if submit_gen:
    st.session_state.resp = None
    st.session_state.error = None
    if not sentence or not sentence.strip():
        st.session_state.error = "Oops! Please type a sentence first."
    else:
        with st.spinner("Creating your magical activities... Please wait!"):
            try:
                resp = requests.post(
                    f"{API_BASE}/api/generate",
                    json={"sentence": sentence, "subject": subject, "cls": cls},
                    timeout=60
                )
            except Exception as e:
                st.session_state.error = f"Oh no! Network problem: {e}"
                resp = None

            if resp is not None:
                try:
                    j = resp.json()
                except Exception as e:
                    st.session_state.error = f"Hmm, something went wrong: {e}"
                    j = {"success": False, "generated": {"raw_output": resp.text}}
                if not resp.ok:
                    st.session_state.error = j.get("detail", "Server had a problem")
                    st.session_state.resp = j
                else:
                    st.session_state.resp = j
                    g = j.get("generated", {}) if isinstance(j, dict) else {}
                    # Populate editable fields
                    math_q = g.get("math_questions")
                    evs_q = g.get("evs_questions_and_story")
                    eng_q = g.get("english_questions_and_story")
                    draw_p = g.get("drawing_prompt")
                    st.session_state.mathQ = math_q if isinstance(math_q, list) else ([math_q] if math_q else [])
                    st.session_state.evsQ = evs_q if isinstance(evs_q, list) else ([evs_q] if evs_q else [])
                    st.session_state.engQ = eng_q if isinstance(eng_q, list) else ([eng_q] if eng_q else [])
                    st.session_state.drawPrompt = draw_p or ""

# Show errors with fun message
if st.session_state.error:
    st.error(st.session_state.error)

# Display results if present
if st.session_state.resp and st.session_state.resp.get("success"):
    st.markdown("---")
    st.markdown("<h2>YOUR AMAZING ACTIVITIES ARE READY!</h2>", unsafe_allow_html=True)
    st.balloons()
    
    g = st.session_state.resp.get("generated", {})

    # Results layout with super colorful cards
    r1, r2 = st.columns(2)
    with r1:
        st.markdown("""
        <div class='result-card math-card'>
            <h4 style='color: #FF1744; text-align: center;'>🔢 MATH QUESTIONS 🔢</h4>
        </div>
        """, unsafe_allow_html=True)
        math_display = g.get("math_questions") if isinstance(g.get("math_questions"), (list,str)) else st.session_state.mathQ
        st.code(pretty_json(math_display), language="json")
        
    with r2:
        st.markdown("""
        <div class='result-card evs-card'>
            <h4 style='color: #00C853; text-align: center;'>🌍 EVS QUESTIONS & STORY 🌍</h4>
        </div>
        """, unsafe_allow_html=True)
        evs_display = g.get("evs_questions_and_story") if isinstance(g.get("evs_questions_and_story"), (list,str)) else st.session_state.evsQ
        st.code(pretty_json(evs_display), language="json")

    r3, r4 = st.columns(2)
    with r3:
        st.markdown("""
        <div class='result-card english-card'>
            <h4 style='color: #2979FF; text-align: center;'>📚 ENGLISH QUESTIONS & STORY 📚</h4>
        </div>
        """, unsafe_allow_html=True)
        eng_display = g.get("english_questions_and_story") if isinstance(g.get("english_questions_and_story"), (list,str)) else st.session_state.engQ
        st.code(pretty_json(eng_display), language="json")
        
    with r4:
        st.markdown("""
        <div class='result-card drawing-card'>
            <h4 style='color: #FF6D00; text-align: center;'>🎨 DRAWING PROMPT 🎨</h4>
        </div>
        """, unsafe_allow_html=True)
        draw_display = g.get("drawing_prompt") if g.get("drawing_prompt") else st.session_state.drawPrompt
        st.code(pretty_json(draw_display), language="json")

    st.markdown("---")
    st.markdown("<div class='section-header'><h3 style='color: white; margin: 0;'>Teacher's Corner - Make It Even Better!</h3></div>", unsafe_allow_html=True)
    st.markdown("<p class='caption' style='text-align: center;'>Teachers can edit and improve the activities here</p>", unsafe_allow_html=True)

    # Editable grid with colorful labels
    colA, colB = st.columns([1,1])
    with colA:
        st.markdown("**🔢 Edit Math Questions**")
        math_input = st.text_area(
            "Math Questions (one per line)",
            value="\n".join(st.session_state.mathQ),
            height=150,
            key="math_input",
            label_visibility="collapsed"
        )
        
        st.markdown("**🌍 Edit EVS Questions & Story**")
        evs_input = st.text_area(
            "EVS Questions & Story (one per line)",
            value="\n".join(st.session_state.evsQ),
            height=150,
            key="evs_input",
            label_visibility="collapsed"
        )
        
    with colB:
        st.markdown("**📚 Edit English Questions & Story**")
        eng_input = st.text_area(
            "English Questions & Story (one per line)",
            value="\n".join(st.session_state.engQ),
            height=150,
            key="eng_input",
            label_visibility="collapsed"
        )
        
        st.markdown("**🎨 Edit Drawing Prompt**")
        draw_input = st.text_area(
            "Drawing Prompt",
            value=st.session_state.drawPrompt,
            height=150,
            key="draw_input",
            label_visibility="collapsed"
        )

    # Update session values when edited
    st.session_state.mathQ = [s.strip() for s in math_input.splitlines() if s.strip()]
    st.session_state.evsQ = [s.strip() for s in evs_input.splitlines() if s.strip()]
    st.session_state.engQ = [s.strip() for s in eng_input.splitlines() if s.strip()]
    st.session_state.drawPrompt = draw_input

    st.markdown("<br>", unsafe_allow_html=True)
    
    # Save correction buttons with ultra-fun styling
    save_col1, save_col2 = st.columns([1,1])
    with save_col1:
        if st.button("💾 SAVE TO SERVER 💾", use_container_width=True):
            corrected = {
                "input": f"Generate activities for class {cls} subject {subject}: {sentence}",
                "corrected_output": {
                    "math_questions": st.session_state.mathQ,
                    "evs_questions_and_story": st.session_state.evsQ,
                    "english_questions_and_story": st.session_state.engQ,
                    "drawing_prompt": st.session_state.drawPrompt,
                },
                "meta": {"subject": subject, "class": cls, "source": "frontend"},
                "timestamp": datetime.utcnow().isoformat()
            }
            
            try:
                r = requests.post(f"{API_BASE}/api/save_correction", json=corrected, timeout=20)
                if r.ok:
                    st.success("🎉 Yay! Your changes are saved! 🎉")
                    st.balloons()
                else:
                    st.warning("Oops! Server save didn't work. Download it instead!")
                    st.download_button(
                        "📥 Download Correction",
                        data=download_bytes(corrected),
                        file_name=f"correction_{int(datetime.now().timestamp())}.json",
                        mime="application/json"
                    )
            except Exception as e:
                st.error(f"Can't reach server: {e}")
                st.download_button(
                    "📥 Download Correction",
                    data=download_bytes(corrected),
                    file_name=f"correction_{int(datetime.now().timestamp())}.json",
                    mime="application/json"
                )

    with save_col2:
        backup = {
            "input": sentence,
            "correction": {
                "math_questions": st.session_state.mathQ,
                "evs": st.session_state.evsQ,
                "english": st.session_state.engQ,
                "drawing_prompt": st.session_state.drawPrompt
            },
            "metadata": {"subject": subject, "class": cls}
        }
        st.download_button(
            "📥 DOWNLOAD BACKUP 📥",
            data=download_bytes(backup),
            file_name=f"backup_{int(datetime.now().timestamp())}.json",
            mime="application/json",
            use_container_width=True
        )

else:
    st.info("🌟 No activities yet! Type a sentence above and click the button to create fun learning activities! 🌟")

# Ultra-fun footer
st.markdown("---")
st.markdown(
    f"<p class='caption' style='text-align: center; font-size: 1.1rem;'>🎨 Connected to: {API_BASE} | ⏰ Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} 🎨</p>",
    unsafe_allow_html=True
)
