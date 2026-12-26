import os, csv, io, json, base64, hashlib, datetime, urllib.request, urllib.error, urllib.parse
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="FitMind AI", page_icon="⚡", layout="centered")
st.markdown("""<style>
.hero{background:linear-gradient(135deg,#4c1d95,#be185d 60%,#fb7185);padding:32px 24px;border-radius:28px;margin-bottom:16px}
.hero h1{color:#fff;margin:0;font-size:2.4rem}.hero p{color:#ffe4ec;margin:8px 0 0}
div.stButton>button{min-height:60px;border-radius:18px;font-weight:700}
</style>""", unsafe_allow_html=True)

hi = st.sidebar.toggle("हिंदी")
def t(en, h): return h if hi else en
PAGES = {"home": ("🏠 Home", "🏠 होम"), "ai": ("🎙️ AI Coach", "🎙️ AI कोच"), "med": ("💊 Medicine Info", "💊 दवा जानकारी"),
         "body": ("📊 Dashboard", "📊 डैशबोर्ड"), "diet": ("🥗 Diet", "🥗 डाइट"), "video": ("▶️ Videos", "▶️ वीडियो"),
         "track": ("📈 Progress", "📈 प्रोग्रेस")}
def name(p): return t(*PAGES[p])
def go(p): st.session_state.page = p
for k, v in {"chat": [], "logs": [], "calls": 0, "last_audio": ""}.items():
    st.session_state.setdefault(k, v)
page = st.sidebar.radio(t("Menu", "मेन्यू"), list(PAGES), format_func=name, key="page")

def secret(k, default=""):
    try:
        return st.secrets.get(k, os.getenv(k, default))
    except Exception:
        return os.getenv(k, default)

SYSTEM = ("You are FitMind, a friendly expert assistant. Answer any topic clearly and briefly in the user's language. "
          "For medicines explain uses, common side effects, interactions and warnings, but never prescribe or give a personal dose; "
          "say to confirm with a doctor or pharmacist, and admit when unsure. For emergencies say to call 112 first. "
          "For self-harm thoughts respond with care and give Tele-MANAS 14416 and 112. Refuse harmful requests.")

def ask_ai(contents):
    key = secret("GEMINI_API_KEY")
    if not key:
        return t("AI is not switched on yet. The app owner needs to add GEMINI_API_KEY in Secrets.",
                 "AI अभी चालू नहीं है। ऐप के मालिक को Secrets में GEMINI_API_KEY जोड़नी होगी।")
    if st.session_state.calls >= 30:
        return t("Question limit reached for this visit.", "इस बार के सवालों की सीमा पूरी हो गई।")
    st.session_state.calls += 1
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{secret('GEMINI_MODEL', 'gemini-3.8-flash')}:generateContent"
    body = json.dumps({"system_instruction": {"parts": [{"text": SYSTEM}]}, "contents": contents}).encode()
    req = urllib.request.Request(url, body, {"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = json.load(r)
        return "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"] if not p.get("thought"))
    except urllib.error.HTTPError as e:
        return t(f"AI error {e.code}. Please try again later.", f"AI error {e.code}। थोड़ी देर बाद कोशिश करें।")
    except Exception:
        return t("No answer received. Please try again.", "जवाब नहीं मिला। दोबारा कोशिश करें।")

def speak_button(text):
    safe = json.dumps(text.replace("*", "").replace("#", "")).replace("<", "\\u003c")
    components.html(f"""<button style="padding:10px 18px;border:0;border-radius:14px;background:#7c3aed;color:#fff"
    onclick='speechSynthesis.cancel();var u=new SpeechSynthesisUtterance({safe});u.lang="{'hi-IN' if hi else 'en-IN'}";speechSynthesis.speak(u)'>🔊 {t('Listen', 'सुनें')}</button>
    <button style="padding:10px;border:0;border-radius:14px" onclick="speechSynthesis.cancel()">⏹</button>""", height=55)

if page != "home":
    st.button(t("⬅ Home", "⬅ होम"), on_click=go, args=("home",))
    st.title(name(page))

if page == "home":
    st.markdown(f'<div class="hero"><h1>FitMind AI ⚡</h1><p>{t("Your coach for fitness, food and every question.", "फ़िटनेस, खाना और हर सवाल के लिए आपका कोच।")}</p></div>', unsafe_allow_html=True)
    cols = st.columns(2)
    for i, p in enumerate(list(PAGES)[1:]):
        cols[i % 2].button(name(p), on_click=go, args=(p,), use_container_width=True)

elif page == "ai":
    q = st.chat_input(t("Ask anything", "कुछ भी पूछें"))
    audio = st.audio_input(t("Or ask by voice", "या बोलकर पूछें")) if hasattr(st, "audio_input") else None
    part, label = None, None
    if q:
        part, label = {"text": q}, q
    elif audio:
        raw = audio.getvalue()
        digest = hashlib.md5(raw).hexdigest()
        if digest != st.session_state.last_audio:
            st.session_state.last_audio = digest
            part = {"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(raw).decode()}}
            label = t("🎤 Voice question", "🎤 बोला गया सवाल")
    if part:
        history = [{"role": r, "parts": [{"text": x}]} for r, x in st.session_state.chat[-8:]]
        with st.spinner(t("Thinking…", "सोच रहा हूँ…")):
            ans = ask_ai(history + [{"role": "user", "parts": [part]}])
        st.session_state.chat += [("user", label), ("model", ans)]
    for role, text in st.session_state.chat:
        st.chat_message("user" if role == "user" else "assistant").markdown(text)
    if st.session_state.chat:
        speak_button(st.session_state.chat[-1][1])
    st.caption(t("AI can be wrong. Don't share private information.", "AI ग़लत हो सकता है। निजी जानकारी न डालें।"))

elif page == "med":
    drug = st.text_input(t("Medicine name", "दवा का नाम"), placeholder="Paracetamol")
    if st.button(t("Get information", "जानकारी लें"), type="primary") and drug.strip():
        with st.spinner("…"):
            st.markdown(ask_ai([{"role": "user", "parts": [{"text": f"Explain the medicine '{drug}' in {'Hindi' if hi else 'English'}: uses, side effects, who should avoid it, interactions."}]}]))
    st.error(t("AI-written information. Check the label and ask a doctor or pharmacist before taking any medicine.",
               "यह AI की लिखी जानकारी है। कोई भी दवा लेने से पहले लेबल पढ़ें और डॉक्टर या फार्मासिस्ट से पूछें।"))

elif page == "body":
    with st.form("body"):
        age = st.number_input(t("Age", "उम्र"), 15, 100, 28)
        sex = st.selectbox(t("Sex", "लिंग"), ["Male", "Female"])
        height = st.number_input(t("Height (cm)", "लंबाई (cm)"), 120.0, 230.0, 170.0)
        weight = st.number_input(t("Weight (kg)", "वज़न (kg)"), 30.0, 250.0, 70.0)
        goal = st.selectbox(t("Goal", "लक्ष्य"), ["Lose weight", "Maintain weight", "Gain weight"])
        ok = st.form_submit_button(t("Calculate", "कैलकुलेट करें"))
    if ok and age < 18:
        st.info(t("Under 18, please see a doctor with a parent for targets.", "18 से कम उम्र में माता-पिता के साथ डॉक्टर से सलाह लें।"))
    elif ok:
        m = height / 100
        bmi = weight / m**2
        change = {"Lose weight": -400, "Maintain weight": 0, "Gain weight": 300}[goal]
        if bmi < 18.5:
            change = max(change, 0)
        kcal = (10*weight + 6.25*height - 5*age + (5 if sex == "Male" else -161)) * 1.375 + change
        a, b, c = st.columns(3)
        a.metric("BMI", f"{bmi:.1f}")
        b.metric("kcal", f"{max(1200, round(kcal)):,}")
        c.metric("Protein (g)", f"{min(weight, 25*m*m)*1.2:.0f}+")
        st.caption(t("Estimates for lightly active adults.", "हल्के सक्रिय वयस्कों के लिए अनुमान।"))

elif page == "diet":
    kind = st.selectbox(t("Preference", "पसंद"), ["Vegetarian", "Vegan", "Eggitarian", "Non-vegetarian"])
    protein = {"Vegetarian": ["Paneer", "Dal", "Rajma", "Soya"], "Vegan": ["Tofu", "Dal", "Chole", "Soya"],
               "Eggitarian": ["Egg", "Dal", "Paneer", "Rajma"], "Non-vegetarian": ["Chicken", "Fish", "Egg", "Dal"]}[kind]
    for i, day in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]):
        with st.expander(day):
            st.write(f"**Breakfast:** {['Poha', 'Oats', 'Besan chilla'][i % 3]} + fruit")
            st.write(f"**Lunch:** {protein[i % 4]} + roti/rice + salad")
            st.write(f"**Dinner:** {protein[(i+1) % 4]} + vegetables + roti")

elif page == "video":
    videos = {"Pilates (beginner)": "lCg_gh_fppI", "Low impact cardio": "zfgEwSvatqY", "Yoga": "--jhKVdZOJM"}
    pick = st.selectbox(t("Choose a video", "वीडियो चुनें"), list(videos))
    st.video("https://www.youtube.com/watch?v=" + videos[pick])
    ex = st.text_input(t("Search any exercise", "कोई भी एक्सरसाइज़ खोजें"), "squat")
    st.link_button(t("Search on YouTube", "YouTube पर खोजें"), "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(ex + " proper form"))

elif page == "track":
    with st.form("log", clear_on_submit=True):
        kind = st.selectbox(t("What to log", "क्या दर्ज करें"), ["Weight (kg)", "Exercise (min)", "Water (glasses)"])
        val = st.number_input(t("Value", "संख्या"), 1.0, 600.0, 30.0)
        if st.form_submit_button(t("Save", "सेव करें")):
            st.session_state.logs.append({"date": str(datetime.date.today()), "type": kind, "value": val})
    if st.session_state.logs:
        df = pd.DataFrame(st.session_state.logs)
        for kind, g in df.groupby("type"):
            st.subheader(kind)
            st.line_chart(g.reset_index(drop=True)["value"])
        st.download_button(t("Download data", "डेटा डाउनलोड करें"), df.to_csv(index=False), "progress.csv")
    st.info(t("Data is cleared on refresh.", "रिफ़्रेश करने पर डेटा मिट जाता है।"))
