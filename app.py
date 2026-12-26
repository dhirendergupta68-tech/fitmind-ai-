import os, csv, io, datetime
import pandas as pd
import streamlit as st

st.set_page_config(page_title="FitMind AI", page_icon="💚", layout="wide")

st.markdown("""<style>
.stApp{background:#f4f9f6;color:#10271c}
section[data-testid="stSidebar"]{background:#fff}
.hero{background:#0b5135;padding:30px 24px;border-radius:24px 24px 24px 6px;margin-bottom:18px}
.hero h1{color:#fff;margin:0;font-size:2.3rem}.hero p{color:#cfeedd;margin:8px 0 0}
div.stButton>button{background:#087747;color:#fff;border:0;border-radius:14px;min-height:56px;font-weight:600}
div.stButton>button:hover{background:#065f39;color:#fff}
[data-testid="stMetric"]{background:#fff;border-left:5px solid #35b779;padding:12px 16px;border-radius:10px}
</style>""", unsafe_allow_html=True)

hi = st.sidebar.selectbox("Language / भाषा", ["English", "हिंदी"]) == "हिंदी"
def t(en, hindi): return hindi if hi else en

PAGES = {"home": ("🏠 Home", "🏠 होम"), "body": ("📊 My Dashboard", "📊 मेरा डैशबोर्ड"),
         "diet": ("🥗 Diet Planner", "🥗 डाइट प्लानर"), "workout": ("🏋️ Workout Plan", "🏋️ वर्कआउट प्लान"),
         "ai": ("💬 AI Assistant", "💬 AI सहायक"), "track": ("📈 Progress", "📈 प्रोग्रेस"),
         "health": ("💊 Supplement Guide", "💊 सप्लीमेंट गाइड")}
def name(p): return t(*PAGES[p])
def go(p): st.session_state.page = p

# Each visitor's data stays in their own session (not shared with others)
st.session_state.setdefault("logs", [])
st.sidebar.title("💚 FitMind AI")
page = st.sidebar.radio(t("Go to", "जाएँ"), list(PAGES), format_func=name, key="page")
DISCLAIMER = t("Educational information only, not a substitute for a doctor or dietitian.",
               "केवल सामान्य जानकारी, डॉक्टर या डाइटीशियन की सलाह का विकल्प नहीं।")

def add_log(kind, item, value):
    st.session_state.logs.append({"date": str(datetime.date.today()), "type": kind, "item": item, "value": value})

if page != "home":
    st.button(t("⬅ Home", "⬅ होम"), on_click=go, args=("home",))
    st.title(name(page))

if page == "home":
    st.markdown(f'<div class="hero"><h1>FitMind AI 💚</h1><p>{t("Build healthy habits, one day at a time.", "हर दिन एक अच्छी आदत।")}</p></div>', unsafe_allow_html=True)
    cols = st.columns(2)
    for i, p in enumerate(list(PAGES)[1:]):
        cols[i % 2].button(name(p), on_click=go, args=(p,), use_container_width=True)
    tips = [t("Walk for 10 minutes after a meal.", "खाने के बाद 10 मिनट टहलें।"),
            t("Add a protein food to every meal.", "हर भोजन में प्रोटीन वाली चीज़ शामिल करें।"),
            t("Aim for 7 to 9 hours of sleep.", "7 से 9 घंटे की नींद लें।")]
    st.success(t("Today's tip: ", "आज की टिप: ") + tips[datetime.date.today().toordinal() % 3])

elif page == "body":
    with st.form("body"):
        a, b = st.columns(2)
        age = a.number_input(t("Age", "उम्र"), 15, 100, 28)
        sex = a.selectbox(t("Sex (for calorie formula)", "लिंग (कैलोरी फ़ॉर्मूला के लिए)"), ["Male", "Female"])
        height = a.number_input(t("Height (cm)", "लंबाई (cm)"), 120.0, 230.0, 170.0)
        weight = b.number_input(t("Weight (kg)", "वज़न (kg)"), 30.0, 250.0, 70.0)
        act = b.selectbox(t("Activity", "गतिविधि"), ["Sedentary", "Light", "Moderate", "Very active"])
        goal = b.selectbox(t("Goal", "लक्ष्य"), ["Lose weight", "Maintain weight", "Gain weight"])
        ok = st.form_submit_button(t("Calculate", "कैलकुलेट करें"))
    if ok and age < 18:
        st.info(t("Adult BMI and calorie targets don't apply under 18. Please talk to a doctor or dietitian with a parent.",
                  "18 साल से कम उम्र पर वयस्कों वाले BMI और कैलोरी लक्ष्य लागू नहीं होते। माता-पिता के साथ डॉक्टर या डाइटीशियन से बात करें।"))
    elif ok:
        m = height / 100
        bmi = weight / m**2
        factor = {"Sedentary": 1.2, "Light": 1.375, "Moderate": 1.55, "Very active": 1.725}[act]
        tdee = (10*weight + 6.25*height - 5*age + (5 if sex == "Male" else -161)) * factor
        change = {"Lose weight": -400, "Maintain weight": 0, "Gain weight": 300}[goal]
        if bmi < 18.5 and change < 0:
            change = 0
            st.warning(t("Your BMI is low, so no calorie cut is suggested. Please see a doctor.",
                         "आपका BMI कम है, इसलिए कैलोरी घटाने की सलाह नहीं है। डॉक्टर से मिलें।"))
        ref = min(weight, 25*m**2)
        x, y = st.columns(2)
        x.metric("BMI", f"{bmi:.1f}")
        y.metric(t("Calories per day", "रोज़ की कैलोरी"), f"{max(1200, round(tdee + change)):,}")
        x.metric(t("Protein per day", "रोज़ का प्रोटीन"), f"{ref*1.2:.0f}–{ref*1.6:.0f} g")
        y.metric(t("Healthy weight range", "स्वस्थ वज़न सीमा"), f"{18.5*m*m:.0f}–{24.9*m*m:.0f} kg")
        st.caption(t("Estimates only. They may not suit pregnancy, kidney disease or other conditions.",
                     "ये केवल अनुमान हैं। गर्भावस्था, किडनी रोग या दूसरी बीमारी में लागू न भी हों।"))

elif page == "diet":
    kind = st.selectbox(t("Diet preference", "खाने की पसंद"), ["Vegetarian", "Vegan", "Eggitarian", "Non-vegetarian"])
    menu = {
        "Vegetarian": (["Vegetable poha + curd", "Oats + milk + nuts", "Besan chilla + curd"],
                       ["Roti + dal + sabzi + salad", "Rice + rajma + salad", "Roti + chole + curd"],
                       ["Paneer sabzi + roti", "Soya pulao + raita", "Dal khichdi + curd"]),
        "Vegan": (["Oats + soy milk + nuts", "Vegetable poha + peanuts", "Besan chilla"],
                  ["Roti + dal + sabzi + salad", "Rice + rajma + salad", "Roti + chole"],
                  ["Tofu sabzi + roti", "Soya pulao", "Dal khichdi + vegetables"]),
        "Eggitarian": (["Eggs + toast", "Vegetable poha + boiled egg", "Oats + milk + nuts"],
                       ["Roti + dal + sabzi + curd", "Egg curry + rice", "Rice + rajma + salad"],
                       ["Egg bhurji + roti", "Paneer sabzi + roti", "Dal khichdi + curd"]),
        "Non-vegetarian": (["Eggs + toast", "Oats + milk + nuts", "Vegetable poha + boiled egg"],
                           ["Chicken curry + rice + salad", "Roti + dal + sabzi", "Fish curry + rice"],
                           ["Grilled chicken + vegetables + roti", "Dal khichdi + curd", "Egg bhurji + roti"])}[kind]
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    plan = [{"Day": d, "Breakfast": menu[0][i % 3], "Lunch": menu[1][(i+1) % 3],
             "Snack": ["Fruit", "Roasted chana", "Fruit + nuts"][(i+2) % 3], "Dinner": menu[2][i % 3]}
            for i, d in enumerate(days)]
    for row in plan:
        with st.expander(row["Day"]):
            for k in ["Breakfast", "Lunch", "Snack", "Dinner"]:
                st.write(f"**{k}:** {row[k]}")
    st.download_button(t("Download week plan", "हफ़्ते का प्लान डाउनलोड करें"),
                       pd.DataFrame(plan).to_csv(index=False), "fitmind_diet.csv")

elif page == "workout":
    level = st.radio(t("Level", "स्तर"), ["Beginner", "Intermediate"], horizontal=True)
    sets = "2 × 10" if level == "Beginner" else "3 × 12"
    week = [("Mon: Legs", ["Squat", "Lunge", "Glute bridge"]), ("Tue: Chest and arms", ["Push-up", "Chair dip", "Shoulder press"]),
            ("Wed: Walk and mobility", ["Brisk walk", "Yoga stretch"]), ("Thu: Back and core", ["Backpack row", "Bird dog", "Plank"]),
            ("Fri: Full body", ["Squat", "Push-up", "Glute bridge"]), ("Sat: Cardio", ["Cycling", "Brisk walk"]), ("Sun: Rest", [])]
    for day, moves in week:
        with st.expander(day):
            if not moves:
                st.write(t("Rest and recover.", "आराम करें।"))
            for mv in moves:
                timed = mv in ("Brisk walk", "Yoga stretch", "Cycling", "Plank")
                amount = ("20–30 sec" if mv == "Plank" else "15–30 min") if timed else sets
                st.link_button(f"▶ {mv}: {amount}", "https://www.youtube.com/results?search_query=" + mv.replace(" ", "+") + "+proper+form", use_container_width=True)
    st.warning(t("Stop if you feel sharp pain, dizziness or chest discomfort.", "तेज़ दर्द, चक्कर या सीने में तकलीफ़ हो तो रुक जाएँ।"))

elif page == "ai":
    q = st.chat_input(t("Ask about fitness or food", "फिटनेस या खाने के बारे में पूछें"))
    if q:
        st.chat_message("user").write(q)
        low = q.lower()
        key = os.getenv("OPENAI_API_KEY", "").strip()
        if any(w in low for w in ["chest pain", "can't breathe", "cannot breathe", "बेहोश", "सीने में दर्द", "सांस नहीं"]):
            ans = t("This may be urgent. Get emergency medical care now.", "यह आपात स्थिति हो सकती है। तुरंत आपात चिकित्सा सहायता लें (112)।")
        elif any(w in low for w in ["dose", "dosage", "medicine for", "antibiotic", "कितनी गोली", "कितनी दवा", "दवा"]):
            ans = t("I can't choose a medicine or dose. Please ask a doctor or pharmacist.", "मैं दवा या डोज़ तय नहीं कर सकता। डॉक्टर या फार्मासिस्ट से पूछें।")
        else:
            ans = t("Demo answer: stay regular, sleep well, eat balanced meals and increase activity slowly.",
                    "डेमो जवाब: नियमित रहें, अच्छी नींद लें, संतुलित खाएँ और गतिविधि धीरे-धीरे बढ़ाएँ।")
            if key:
                try:
                    from openai import OpenAI
                    ans = OpenAI(api_key=key).responses.create(
                        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
                        instructions="You are a cautious fitness and nutrition educator. Answer in the user's language. Never diagnose, prescribe or give drug doses.",
                        input=q).output_text
                except Exception:
                    st.error(t("AI is unavailable right now, showing a demo answer.", "AI अभी उपलब्ध नहीं है, डेमो जवाब दिख रहा है।"))
        st.chat_message("assistant").write(ans)

elif page == "track":
    with st.form("log", clear_on_submit=True):
        kind = st.selectbox(t("What to log", "क्या दर्ज करें"), ["Weight (kg)", "Exercise (minutes)", "Water (glasses)"])
        val = st.number_input(t("Value", "संख्या"), 1.0, 600.0, 30.0)
        if st.form_submit_button(t("Save", "सेव करें")):
            add_log(kind, kind, val)
    up = st.file_uploader(t("Restore a saved file", "सेव की हुई फ़ाइल वापस लाएँ"), type="csv")
    if up and st.button(t("Restore", "वापस लाएँ")):
        st.session_state.logs = [dict(r, value=float(r["value"])) for r in csv.DictReader(io.StringIO(up.getvalue().decode("utf-8")))]
    if st.session_state.logs:
        df = pd.DataFrame(st.session_state.logs)
        for kind, group in df.groupby("type"):
            st.subheader(kind)
            st.line_chart(group.reset_index(drop=True)["value"])
        st.dataframe(df, use_container_width=True)
        st.download_button(t("Download my data", "मेरा डेटा डाउनलोड करें"), df.to_csv(index=False), "fitmind_progress.csv")
    st.info(t("Data is cleared when you close or refresh the page. Download it to keep it.",
              "पेज बंद या रिफ़्रेश करने पर डेटा मिट जाता है। रखने के लिए डाउनलोड करें।"))

elif page == "health":
    topics = {
        "Vitamin B12": t("Supports red blood cells and nerves. A clinician should assess deficiency.", "ख़ून की कोशिकाओं और नसों के लिए ज़रूरी। कमी की जाँच डॉक्टर से कराएँ।"),
        "Vitamin D": t("Helps absorb calcium. Too much can harm; discuss testing and dose.", "कैल्शियम सोखने में मदद करता है। ज़्यादा लेना नुकसानदायक हो सकता है।"),
        "Protein powder": t("A food supplement, not a medicine. Check ingredients and allergens.", "यह फ़ूड सप्लीमेंट है, दवा नहीं। सामग्री और एलर्जी जाँचें।"),
        "Creatine": t("Well studied for strength. Ask a doctor first if you have kidney disease, are pregnant or take medicines.", "ताक़त के लिए अच्छी तरह अध्ययन किया गया। किडनी रोग, गर्भावस्था या दवा चल रही हो तो पहले डॉक्टर से पूछें।"),
        "Iron": t("Not for everyone. Take only after a confirmed deficiency.", "हर किसी के लिए नहीं। कमी की पुष्टि के बाद ही लें।"),
        "Painkillers": t("Do not combine them or exceed the label. Ask a pharmacist.", "इन्हें मिलाकर या लेबल से ज़्यादा न लें। फार्मासिस्ट से पूछें।")}
    for k, v in topics.items():
        with st.expander(k):
            st.write(v)

st.divider()
st.caption(DISCLAIMER)
