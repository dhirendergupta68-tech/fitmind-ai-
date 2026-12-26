import os, sqlite3, datetime, math
import streamlit as st

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "fitmind.db")

st.set_page_config(page_title="FitMind AI", page_icon="💚", layout="wide")

# ---------- Database ----------
def db():
    con = sqlite3.connect(DB_PATH, check_same_thread=False)
    con.execute("""CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT, category TEXT, detail TEXT, value REAL
    )""")
    return con

def save_log(category, detail, value=None):
    con = db()
    con.execute("INSERT INTO logs(created_at, category, detail, value) VALUES(?,?,?,?)",
                (datetime.datetime.now().isoformat(timespec="minutes"), category, detail, value))
    con.commit()
    con.close()

def get_logs(category=None):
    con = db()
    if category:
        rows = con.execute("SELECT created_at, detail, value FROM logs WHERE category=? ORDER BY id DESC LIMIT 30",
                           (category,)).fetchall()
    else:
        rows = con.execute("SELECT created_at, category, detail, value FROM logs ORDER BY id DESC LIMIT 30").fetchall()
    con.close()
    return rows

# ---------- Language ----------
LANG = {
 "English": {
  "tagline":"Your personal fitness, nutrition & wellness companion",
  "home":"Overview", "assistant":"AI Assistant", "profile":"My Profile",
  "diet":"Diet Planner", "workout":"Workout Library", "track":"Progress Tracker",
  "health":"Medicine & Supplement Guide", "welcome":"Build healthy habits, one day at a time.",
  "ask":"Ask a fitness or nutrition question", "send":"Get answer",
  "disclaimer":"Educational information only — not a diagnosis or a substitute for a doctor, dietitian or pharmacist.",
 },
 "हिंदी": {
  "tagline":"आपका व्यक्तिगत फिटनेस, डाइट और वेलनेस साथी",
  "home":"होम", "assistant":"AI सहायक", "profile":"मेरी प्रोफ़ाइल",
  "diet":"डाइट प्लानर", "workout":"वर्कआउट लाइब्रेरी", "track":"प्रोग्रेस ट्रैकर",
  "health":"दवा और सप्लीमेंट गाइड", "welcome":"हर दिन छोटी अच्छी आदतें बनाएँ।",
  "ask":"फिटनेस या डाइट से जुड़ा सवाल पूछें", "send":"जवाब पाएँ",
  "disclaimer":"यह केवल सामान्य जानकारी है—डॉक्टर, डाइटीशियन या फार्मासिस्ट की सलाह का विकल्प नहीं।",
 }
}

if "language" not in st.session_state:
    st.session_state.language = "English"
lang_choice = st.sidebar.selectbox("Language / भाषा", ["English", "हिंदी"],
                                   index=0 if st.session_state.language=="English" else 1)
st.session_state.language = lang_choice
T = LANG[lang_choice]

st.sidebar.markdown("# 💚 FitMind AI")
st.sidebar.caption(T["tagline"])
pages = [T["home"], T["assistant"], T["profile"], T["diet"], T["workout"], T["track"], T["health"]]
page = st.sidebar.radio("Navigate / जाएँ", pages)
st.sidebar.divider()
st.sidebar.caption("White • Green • Simple")
st.sidebar.caption("Your data is stored locally in this app's SQLite database.")

# ---------- Styling ----------
st.markdown("""
<style>
.stApp {background:#f7faf8;color:#17231d}
section[data-testid="stSidebar"] {background:#ffffff;border-right:1px solid #e4eee8}
.hero {background:linear-gradient(120deg,#ffffff,#eaf7ef);padding:28px;border:1px solid #dcece2;border-radius:22px}
.hero h1 {color:#11623e;font-size:2.45rem;margin-bottom:4px}
.hero p {color:#52665a;font-size:1.05rem}
.metric {background:white;border:1px solid #e2ece5;padding:18px;border-radius:16px}
.smallnote {color:#63736a;font-size:.88rem}
div.stButton>button {background:#087747;color:white;border-radius:10px;border:0}
div.stButton>button:hover {background:#065f39;color:white}
</style>
""", unsafe_allow_html=True)

def card(title, body):
    st.markdown(f'<div class="metric"><b>{title}</b><br><span>{body}</span></div>', unsafe_allow_html=True)

def bmi_calc(weight, height_cm):
    return weight / ((height_cm/100)**2)

def calorie_estimate(sex, age, weight, height, activity, goal):
    # Mifflin-St Jeor estimate; general estimate only
    base = 10*weight + 6.25*height - 5*age + (5 if sex=="Male" else -161)
    tdee = base * activity
    return max(1200, round(tdee + ( -400 if goal=="Lose weight" else 300 if goal=="Gain weight" else 0)))

def safe_answer(q, language):
    ql = q.lower()
    if any(x in ql for x in ["dose", "dosage", "कितनी गोली", "कितनी दवा", "दवा खाऊ", "medicine for", "antibiotic"]):
        return ("I can explain general medicine information, but I can’t choose a medicine or dose for you. "
                "Please ask a qualified doctor or pharmacist, especially if you have symptoms, take other medicines, "
                "or have a medical condition. If symptoms are severe or sudden, seek urgent medical care." if language=="English" else
                "मैं सामान्य दवा-संबंधी जानकारी समझा सकता हूँ, लेकिन आपके लिए दवा या उसकी डोज़ तय नहीं कर सकता। "
                "लक्षण, दूसरी दवाएँ या कोई बीमारी होने पर योग्य डॉक्टर/फार्मासिस्ट से पूछें। गंभीर या अचानक लक्षण हों तो तुरंत चिकित्सा सहायता लें।")
    if any(x in ql for x in ["chest pain","can't breathe","cannot breathe","बेहोश","सीने में दर्द","सांस नहीं"]):
        return ("This may be urgent. Please seek emergency medical care now rather than relying on a chat response." if language=="English" else
                "यह आपात स्थिति हो सकती है। चैट के जवाब पर निर्भर न रहें—अभी तुरंत आपात चिकित्सा सहायता लें।")
    if language=="हिंदी":
        return ("अच्छा सवाल है। सामान्य तौर पर फिटनेस और डाइट के लिए नियमितता, पर्याप्त नींद, संतुलित भोजन और धीरे-धीरे बढ़ाई गई गतिविधि मददगार होती है। "
                "अपने लक्ष्य, उम्र, स्वास्थ्य स्थिति और रोज़मर्रा की गतिविधि के अनुसार योजना बदलें। "
                "यदि आप अपना लक्ष्य और वर्तमान दिनचर्या बताएँ, तो मैं सामान्य मार्गदर्शन दे सकता हूँ।\n\n"
                "ध्यान दें: यह AI demo जवाब है। वास्तविक AI जवाब पाने के लिए OpenAI API key सेट करें।")
    return ("Good question. In general, sustainable fitness comes from consistency, adequate sleep, balanced meals and gradually progressive activity. "
            "Adjust plans for your goal, age, health conditions and daily activity. Share your goal and routine for more relevant general guidance.\n\n"
            "Note: This is a built-in demo response. Add an OpenAI API key to enable generated AI answers.")

# ---------- Pages ----------
if page == T["home"]:
    st.markdown(f"""
    <div class="hero">
      <h1>FitMind AI 💚</h1>
      <p>{T["tagline"]}</p>
      <h3>{T["welcome"]}</h3>
    </div>
    """, unsafe_allow_html=True)
    st.write("")
    c1,c2,c3 = st.columns(3)
    with c1: card("🥗 "+T["diet"], "Personal calorie estimate and practical meal ideas")
    with c2: card("🏋️ "+T["workout"], "Exercise categories with video search links")
    with c3: card("💬 "+T["assistant"], "Ask questions in English or Hindi")
    st.subheader("Quick start / जल्दी शुरू करें")
    a,b = st.columns(2)
    with a:
        if st.button("Calculate my BMI / BMI निकालें", use_container_width=True):
            st.session_state.quick_page = T["profile"]
            st.info("Open My Profile from the sidebar to enter your details.")
    with b:
        if st.button("Explore workouts / वर्कआउट देखें", use_container_width=True):
            st.session_state.quick_page = T["workout"]
            st.info("Choose Workout Library from the sidebar.")
    st.info(T["disclaimer"])

elif page == T["profile"]:
    st.title("👤 "+T["profile"])
    st.write("Enter details to estimate BMI and daily energy needs. These are screening estimates, not medical measurements.")
    with st.form("profile_form"):
        col1,col2 = st.columns(2)
        with col1:
            age = st.number_input("Age / उम्र", 15, 100, 28)
            sex = st.selectbox("Sex used for calorie equation", ["Male","Female"])
            height = st.number_input("Height (cm) / लंबाई", 120.0, 230.0, 170.0)
        with col2:
            weight = st.number_input("Weight (kg) / वजन", 30.0, 250.0, 90.0)
            activity_label = st.selectbox("Activity / गतिविधि", ["Sedentary","Light","Moderate","Very active"])
            goal = st.selectbox("Goal / लक्ष्य", ["Lose weight","Maintain weight","Gain weight"])
        submitted = st.form_submit_button("Calculate / कैलकुलेट करें")
    if submitted:
        activity = {"Sedentary":1.2,"Light":1.375,"Moderate":1.55,"Very active":1.725}[activity_label]
        bmi = bmi_calc(weight,height)
        kcal = calorie_estimate(sex,age,weight,height,activity,goal)
        x,y = st.columns(2)
        x.metric("BMI", f"{bmi:.1f}")
        y.metric("Estimated daily calories", f"{kcal:,} kcal")
        if bmi < 18.5: st.warning("BMI is below the usual adult reference range. Consider professional advice.")
        elif bmi < 25: st.success("BMI is within the usual adult reference range.")
        elif bmi < 30: st.warning("BMI is in the overweight screening range.")
        else: st.warning("BMI is in the obesity screening range. BMI is not a diagnosis.")
        st.caption("Calorie estimates can be inaccurate, particularly for adolescents, pregnancy, older adults and some medical conditions.")

elif page == T["assistant"]:
    st.title("💬 "+T["assistant"])
    st.caption("Ask in English or Hindi. For AI-generated responses, configure OPENAI_API_KEY.")
    question = st.text_area(T["ask"], height=120, placeholder="e.g. How can I build a beginner workout routine? / शुरुआती वर्कआउट कैसे शुरू करूँ?")
    if st.button(T["send"], type="primary"):
        if not question.strip():
            st.warning("Please enter a question.")
        else:
            api_key = os.getenv("OPENAI_API_KEY", "").strip()
            if api_key:
                try:
                    from openai import OpenAI
                    client = OpenAI(api_key=api_key)
                    response = client.responses.create(
                        model=os.getenv("OPENAI_MODEL","gpt-4.1-mini"),
                        instructions=("You are FitMind AI, a cautious fitness and nutrition education assistant. "
                                      "Answer in the user's language. Do not diagnose, prescribe medicines, recommend drug dosages, "
                                      "or replace clinicians. For medication decisions, direct users to a doctor/pharmacist. "
                                      "Mention uncertainty and red flags. Give general, safe fitness and nutrition education."),
                        input=question
                    )
                    answer = response.output_text
                except Exception as e:
                    answer = safe_answer(question, lang_choice) + "\n\nAPI error: " + str(e)
            else:
                answer = safe_answer(question, lang_choice)
            st.markdown("### FitMind AI")
            st.write(answer)
            save_log("question", question[:500])
    st.info(T["disclaimer"])

elif page == T["diet"]:
    st.title("🥗 "+T["diet"])
    st.write("Simple meal ideas. Adjust portions to your needs, culture, budget and health requirements.")
    diet_type = st.selectbox("Diet preference", ["Vegetarian","Vegan","Eggitarian","Non-vegetarian"])
    goal = st.selectbox("Goal", ["Weight loss","Maintenance","Muscle gain"])
    if diet_type == "Vegetarian":
        meals = [
            ("Breakfast","Oats or vegetable poha + curd / दूध"),
            ("Lunch","2–3 rotis + dal/rajma/chole + sabzi + salad"),
            ("Snack","Fruit + roasted chana or unsweetened yogurt"),
            ("Dinner","Paneer/tofu/soya + vegetables + roti or rice")
        ]
    elif diet_type == "Vegan":
        meals = [("Breakfast","Oats with fortified soy milk + nuts"),("Lunch","Dal/chickpeas + rice/roti + vegetables"),
                 ("Snack","Fruit + roasted chana"),("Dinner","Tofu/soy chunks + vegetables + grains")]
    elif diet_type == "Eggitarian":
        meals = [("Breakfast","Eggs + whole-grain toast or poha"),("Lunch","Dal + roti + vegetables + curd"),
                 ("Snack","Fruit + yogurt"),("Dinner","Egg bhurji + vegetables + roti")]
    else:
        meals = [("Breakfast","Eggs + whole-grain toast"),("Lunch","Chicken/fish + rice/roti + vegetables"),
                 ("Snack","Fruit + yogurt"),("Dinner","Dal + lean protein + vegetables")]
    st.subheader(f"{goal} • {diet_type}")
    for m,d in meals:
        st.markdown(f"**{m}:** {d}")
    st.caption("This is an example template, not a personalized clinical diet. If you have diabetes, kidney disease, food allergies, pregnancy or an eating disorder, seek a registered dietitian/clinician's guidance.")
    st.download_button("Download meal ideas", "\n".join(f"{m}: {d}" for m,d in meals), file_name="fitmind_meal_ideas.txt")

elif page == T["workout"]:
    st.title("🏋️ "+T["workout"])
    st.write("Choose a category to find demonstrations. Check technique and start with a manageable level.")
    categories = {
        "Beginner full body":"beginner full body workout proper form",
        "Chest":"chest workout exercise form",
        "Back":"back workout exercise form",
        "Legs":"leg workout squat lunge form",
        "Arms":"biceps triceps workout exercise form",
        "Core":"beginner core workout safe form",
        "Yoga & mobility":"beginner yoga mobility routine",
        "Home workout":"no equipment home workout beginner"
    }
    for title, query in categories.items():
        with st.expander(title):
            st.write("Watch demonstrations and compare technique from qualified trainers.")
            st.link_button("Search workout videos / वीडियो देखें",
                           "https://www.youtube.com/results?search_query="+query.replace(" ","+"))
    st.warning("Stop if you feel sharp pain, dizziness, chest discomfort or unusual breathlessness. Seek medical advice when needed.")

elif page == T["track"]:
    st.title("📈 "+T["track"])
    tab1,tab2 = st.tabs(["Log weight","Activity log"])
    with tab1:
        with st.form("weight_form"):
            w = st.number_input("Weight (kg)", 25.0, 300.0, 75.0, step=0.1)
            note = st.text_input("Note (optional)")
            ok = st.form_submit_button("Save weight")
        if ok:
            save_log("weight", note or "Weight entry", float(w))
            st.success("Saved locally.")
        rows = get_logs("weight")
        if rows:
            st.dataframe([{"Date":r[0][:16],"Note":r[1],"Weight (kg)":r[2]} for r in rows], use_container_width=True)
    with tab2:
        with st.form("activity_form"):
            activity = st.selectbox("Activity", ["Walking","Strength training","Cycling","Yoga","Other"])
            minutes = st.number_input("Minutes", 1, 600, 30)
            ok2 = st.form_submit_button("Save activity")
        if ok2:
            save_log("activity", activity, float(minutes))
            st.success("Activity saved locally.")
        rows = get_logs("activity")
        if rows:
            st.dataframe([{"Date":r[0][:16],"Activity":r[1],"Minutes":r[2]} for r in rows], use_container_width=True)

elif page == T["health"]:
    st.title("💊 "+T["health"])
    st.write("Plain-language educational topics about common nutrients and supplements.")
    topics = {
      "Vitamin B12":"Vitamin B12 supports red blood cell formation and normal nerve function. Deficiency should be assessed with a clinician; treatment depends on the cause and test results.",
      "Vitamin D":"Vitamin D helps the body absorb calcium and supports bone health. Excess supplementation can be harmful; testing and dosing decisions should be discussed with a clinician.",
      "Protein powder":"Protein powder is a convenient food supplement, not a medicine. Check ingredients, allergens, quality testing and whether it is needed to meet dietary protein needs.",
      "Creatine":"Creatine monohydrate is among the better-studied sports supplements for some strength and high-intensity exercise outcomes. People with kidney disease, pregnancy or relevant medicines should ask a clinician first.",
      "Iron":"Iron supplements are not appropriate for everyone. Unnecessary iron can be harmful; confirm deficiency and the right treatment with a healthcare professional.",
      "Painkillers":"Pain medicines differ in risks and interactions. Do not combine products or exceed label directions; ask a pharmacist/doctor if unsure."
    }
    for topic, desc in topics.items():
        with st.expander(topic):
            st.write(desc)
    st.error("Do not use this website to self-diagnose, start/stop prescription medicines, or decide doses. For urgent symptoms, contact emergency services.")

st.sidebar.divider()
st.sidebar.caption("FitMind AI • Educational wellness tool")
