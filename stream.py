import streamlit as st
import joblib
import re
import pandas as pd
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import streamlit.components.v1 as components
import base64
from collections import Counter

# -----------------------------
# Load model
# -----------------------------
model = joblib.load("cyberbullying_model.pkl")
vectorizer = joblib.load("vectorizer.pkl")

offensive_words = ["stupid", "idiot", "hate", "loser", "dumb", "kill", "ugly", "shut up"]

# -----------------------------
# Page config
# -----------------------------
st.set_page_config(page_title="Cyberbullying Detection 🚀", layout="centered")

# -----------------------------
# Session state
# -----------------------------
if "history" not in st.session_state:
    st.session_state.history = []
if "safe_count" not in st.session_state:
    st.session_state.safe_count = 0
if "bully_count" not in st.session_state:
    st.session_state.bully_count = 0
if "current_page" not in st.session_state:
    st.session_state.current_page = "Home"

# -----------------------------
# 🎨 SIDEBAR BUTTON STYLE (FINAL)
# -----------------------------
st.markdown("""
<style>

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #e3edf7, #d2e3f3);
    padding-top: 20px;
}

/* Buttons EXACT SIZE */
div.stButton > button {
    width: 100% !important;
    height: 55px;
    border-radius: 12px;
    margin: 8px 0;
    background-color: #f2f2f2;
    border: none;
    font-size: 16px;
    font-weight: 500;
    text-align: center;
    transition: 0.3s;
}

div.stButton > button:hover {
    background-color: #e0e0e0;
    transform: scale(1.02);
}

/* Main background */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #f5f7fa, #e4ecf7);
}

/* Message box */
.custom-box {
    padding: 12px;
    border-radius: 12px;
    margin: 8px 0;
}

</style>
""", unsafe_allow_html=True)

# -----------------------------
# Sound
# -----------------------------
def play_sound(file):
    try:
        with open(file, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        components.html(f"""
        <audio autoplay>
        <source src="data:audio/wav;base64,{b64}">
        </audio>
        """, height=0)
    except:
        pass

# -----------------------------
# Severity color
# -----------------------------
def get_severity_color(prob):
    percent = prob * 100
    if percent < 40:
        return "green"
    elif percent < 70:
        return "orange"
    else:
        return "red"

# -----------------------------
# Suggestions (MEDIUM)
# -----------------------------
def show_suggestions(prob):
    percent = prob * 100

    if percent < 40:
        st.info("🟢 Low Risk")
        st.markdown("""
        - No immediate action needed  
        - Monitor conversation  
        - Encourage positive communication  
        """)
    elif percent < 70:
        st.warning("🟠 Medium Risk")
        st.markdown("""
        - Warn the user  
        - Flag the message  
        - Monitor repeated behavior  
        """)
    else:
        st.error("🔴 High Risk")
        st.markdown("""
        - Block or restrict user  
        - Report message  
        - Take strict action  
        """)

# -----------------------------
# Highlight words
# -----------------------------
def highlight_offensive(message, prob):
    color = get_severity_color(prob)

    for word in offensive_words:
        pattern = re.compile(rf"\b({word})\b", re.IGNORECASE)
        message = pattern.sub(
            lambda m: f"<span style='color:{color}; font-weight:bold;'>{m.group(0)}</span>",
            message
        )
    return message

# -----------------------------
# Sidebar Navigation
# -----------------------------
st.sidebar.markdown("### Navigation")

pages = ["Home", "About", "Word Cloud", "Pie Chart", "Download"]

for p in pages:
    if st.sidebar.button(p, use_container_width=True):
        st.session_state.current_page = p

# -----------------------------
# ABOUT
# -----------------------------
# -----------------------------
# ABOUT
# -----------------------------
if st.session_state.current_page == "About":
    st.title("About Cyberbullying Detection System")

    st.markdown("""

Cyberbullying refers to harmful or abusive behavior carried out through digital platforms such as social media, messaging apps, and online communities. It includes insults, threats, harassment, and offensive language that can negatively impact individuals.

This application is an AI-powered Cyberbullying Detection System that analyzes user messages and identifies whether they contain bullying or harmful content.

### ⚙️ How the App Works
1. **User Input**  
   - The user enters a message in the text box.

2. **Text Processing**  
   - The input text is converted into a format suitable for the machine learning model using a vectorizer.

3. **Prediction**  
   - A trained machine learning model analyzes the message and classifies it as:
     - ✅ Safe  
     - 🚨 Bullying  

4. **Probability Score**  
   - The system calculates how confident the prediction is (in percentage).

5. **Highlighting Words**  
   - Offensive words are highlighted in different colors based on severity.

6. **Suggested Actions**  
   - The system provides recommendations like warning, monitoring, or blocking the user.

7. **Visualization**  
   - Word Cloud: Shows frequent bullying words  
   - Pie Chart: Displays safe vs bullying distribution  

### 🎯 Purpose of the Project
- To detect harmful online behavior in real-time  
- To promote safe and respectful communication  
- To assist moderators in identifying abusive content  

### 💡 Key Features
- ✔ AI-based message classification  
- ✔ Real-time detection  
- ✔ Severity-based highlighting  
- ✔ Smart suggestions  
- ✔ Data visualization (Word Cloud & Pie Chart)  
- ✔ Downloadable report  

""")# -----------------------------
# HOME
# -----------------------------
elif st.session_state.current_page == "Home":

    st.markdown("<h1 style='text-align:center; color:red;'>Cyberbullying Detection App 🛡️</h1>", unsafe_allow_html=True)

    user_input = st.text_area("Enter Message")

    if st.button("🔍 Detect Cyberbullying"):
        if user_input.strip():

            vector = vectorizer.transform([user_input])
            prediction = model.predict(vector)[0]

            try:
                prob = model.predict_proba(vector)[0][prediction]
            except:
                prob = 0.8

            if prediction == 1:
                label = f"🚨 Bullying ({prob*100:.1f}%)"
                status = "danger"
                st.session_state.bully_count += 1
                play_sound("alert_sound.wav")
                show_suggestions(prob)
            else:
                label = f"✅ Safe ({prob*100:.1f}%)"
                status = "safe"
                st.session_state.safe_count += 1
                play_sound("pop_sound.wav")
                st.success("Safe message")

            st.session_state.history.append((label, user_input, status, prob))

        else:
            st.warning("Enter text")

    for label, msg, status, prob in reversed(st.session_state.history):
        highlighted = highlight_offensive(msg, prob)
        color_bg = "#FFCCCC" if status == "danger" else "#CCFFCC"

        st.markdown(f"""
        <div class="custom-box" style="background:{color_bg};">
        <b>{label}</b><br>{highlighted}
        </div>
        """, unsafe_allow_html=True)

# -----------------------------
# WORD CLOUD
# -----------------------------
elif st.session_state.current_page == "Word Cloud":
    st.title("Word Cloud")

    st.info("A Word Cloud shows frequently used bullying words. Bigger words = higher frequency.")

    texts = [m for l, m, s, p in st.session_state.history if s == "danger"]

    if texts:
        full_text = " ".join(texts)

        def color_func(*args, **kwargs):
            return ["#ff9999", "#ffcc99", "#ff6666", "#ff9966"][hash(args[0]) % 4]

        wc = WordCloud(background_color="#f7f7f7", color_func=color_func).generate(full_text)

        fig, ax = plt.subplots()
        ax.imshow(wc)
        ax.axis("off")
        st.pyplot(fig)

        words = re.findall(r'\w+', full_text.lower())
        filtered = [w for w in words if w in offensive_words]
        count = Counter(filtered)

        if count:
            df = pd.DataFrame(count.items(), columns=["Word", "Frequency"])
            st.subheader("Bullying Words Table")
            st.table(df)

    else:
        st.info("No data available")

# -----------------------------
# PIE CHART
# -----------------------------
elif st.session_state.current_page == "Pie Chart":
    st.title("Pie Chart")

    st.info("Shows percentage of Safe vs Bullying messages.")

    total = st.session_state.safe_count + st.session_state.bully_count

    if total:
        fig, ax = plt.subplots(figsize=(4,4))
        ax.pie(
            [st.session_state.safe_count, st.session_state.bully_count],
            labels=["Safe", "Bullying"],
            autopct="%1.1f%%",
            colors=["#cce5ff", "#ffcccc"]
        )
        st.pyplot(fig)
    else:
        st.info("No data available")

# -----------------------------
# DOWNLOAD
# -----------------------------
elif st.session_state.current_page == "Download":
    st.title("Download History")

    if st.session_state.history:
        df = pd.DataFrame(st.session_state.history, columns=["Label", "Message", "Status", "Probability"])
        csv = df.to_csv(index=False).encode()
        st.download_button("Download CSV", csv, "history.csv")
    else:
        st.info("No data")