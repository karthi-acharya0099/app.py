import streamlit as st
import sqlite3
import pandas as pd
import uuid
from datetime import datetime
from sarvamai import SarvamAI
import os

# ================= CONFIG =================
ADMIN_PASSWORD = "svmdc@admin123"
client = SarvamAI(
    api_subscription_key=os.getenv(
        "SARVAM_API_KEY",
        "sk_7gnarm8w_HzAGrGNTyn4yyHbFCR51T3RO"
    )
)

st.set_page_config(
    page_title="SVMDC College Enquiry Bot",
    page_icon="🎓",
    layout="wide"
)

# ================= DATABASE =================
def init_db():
    conn = sqlite3.connect("chatbot.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS chats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT,
        user_name TEXT,
        role TEXT,
        message TEXT,
        timestamp TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()


def save_chat(session_id, user_name, role, message):
    conn = sqlite3.connect("chatbot.db")
    c = conn.cursor()

    c.execute("""
    INSERT INTO chats
    (session_id,user_name,role,message,timestamp)
    VALUES (?,?,?,?,?)
    """,
    (
        session_id,
        user_name,
        role,
        message,
        str(datetime.now())
    ))

    conn.commit()
    conn.close()


# ================= SESSION =================
if "user_logged_in" not in st.session_state:
    st.session_state.user_logged_in = False

if "user_name" not in st.session_state:
    st.session_state.user_name = ""

if "is_admin" not in st.session_state:
    st.session_state.is_admin = False

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content":
            """🎓 Welcome to SVMDC College Enquiry Bot

You can ask me about:

• Courses
• Fees
• Facilities
• Student Services

How can I help you today?
"""
        }
    ]

# ================= USER LOGIN PAGE =================
# ================= USER LOGIN PAGE =================
if not st.session_state.user_logged_in:

    # Logo + Heading
    col1, col2 = st.columns([1,5])

    with col1:
        st.image("logo.jpeg", width=100)

    with col2:
        st.markdown(
            """
            <h1 style='margin-top:20px;'>
            🎓 SVMDC College Enquiry Bot
            </h1>
            """,
            unsafe_allow_html=True
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Login Form
    col1, col2, col3 = st.columns([1,2,1])

    with col2:

        st.markdown("### 👨‍🎓 User Login")

        name = st.text_input(
            "User Name",
            placeholder="Enter your name"
        )

        if st.button(
            "Login",
            use_container_width=True
        ):

            if name.strip():

                st.session_state.user_name = name
                st.session_state.user_logged_in = True

                st.rerun()

            else:
                st.error("Please enter your name")

    st.stop()

# ================= SIDEBAR =================
st.sidebar.title("🎓 SVMDC Dashboard")

st.sidebar.success(
    f"Logged in as\n\n{st.session_state.user_name}"
)

# ---------- USER LOGOUT ----------
if st.sidebar.button("🚪 User Logout"):

    st.session_state.user_logged_in = False
    st.session_state.user_name = ""
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! How can I help you today?"
        }
    ]

    st.rerun()

# ---------- ADMIN LOGIN ----------
st.sidebar.markdown("---")
st.sidebar.subheader("🔐 Admin Login")

admin_password = st.sidebar.text_input(
    "Password",
    type="password"
)

if st.sidebar.button("Admin Login"):

    if admin_password == ADMIN_PASSWORD:

        st.session_state.is_admin = True
        st.sidebar.success("Admin Login Successful")

    else:
        st.sidebar.error("Wrong Password")

# ---------- ADMIN PANEL ----------

if st.session_state.is_admin:
    

    st.sidebar.markdown("---")
    st.sidebar.subheader("📊 Admin Panel")

    if st.sidebar.button("Admin Logout"):
        st.session_state.is_admin = False
        st.rerun()

    conn = sqlite3.connect("chatbot.db")
    df = pd.read_sql_query(
        "SELECT * FROM chats ORDER BY id DESC",
        conn
    )
    conn.close()

    if st.sidebar.checkbox("View Chat Logs"):

        st.sidebar.dataframe(
            df,
            use_container_width=True
        )

    csv = df.to_csv(index=False).encode("utf-8")

    st.sidebar.download_button(
        label="📥 Download Chat Logs",
        data=csv,
        file_name="chat_logs.csv",
        mime="text/csv"
    )

# ================= CHATBOT =================
class CollegeEnquiryBot:

    def get_response(self, text):

        text = text.lower()

        if "course" in text or "bca" in text or "bcom" in text:

            return """
🎓 Programs Offered

BCA:
• Python
• Java
• PHP
• JavaScript

B.Com:
• Accounting
• Finance
• HR
• Marketing
"""

        elif "fee" in text:

            return """
💰 Fee Structure

BCA:
₹1,00,000 – ₹2,00,000 per year

B.Com:
₹50,000 – ₹80,000 per year
"""

        elif "facilities" in text or "facility" in text:
            return """
🏫 Campus Facilities

🔬 Computer Labs
📚 Library
🏠 Hostel
📶 WiFi Campus
⚽ Sports Ground

Click the facility buttons below to view images.
"""

        elif "service" in text:

            return """
🛠️ Student Services

• Placement Support

• Career Guidance

• Transport Facility

• Academic Counseling

"""

        elif any(word in text for word in
                 ["hi", "hello", "hey"]):

            return f"""
Hello {st.session_state.user_name}! 👋

Ask me about:

• Courses
• Fees
• Facilities
• Services
"""

        elif any(word in text for word in
                 ["bye", "thank you"]):

            return "Thank you for visiting SVMDC 🎓"

        else:

            try:

                response = client.chat.completions.create(
                    model="sarvam-m",
                    messages=[
                        {
                            "role": "system",
                            "content": """
You are SVMDC College Enquiry Assistant.

Answer politely and help students regarding:
- Courses
- Fees
- Facilities
- Hostel
- Library
- Placements
- Student Services
"""
                        },
                        {
                            "role": "user",
                            "content": text
                        }
                    ]
                )

                return response.choices[0].message.content

            except Exception as e:

                return f"Sarvam AI Error: {str(e)}"

bot = CollegeEnquiryBot()

# ================= HEADER =================
st.title("🎓 SVMDC College Enquiry Bot")

st.success(
    f"Welcome {st.session_state.user_name} 👋"
)

st.markdown("---")
# ================= FACILITY IMAGES =================
def show_facility_images():

    st.markdown("### 🏫 View Facility Images")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("🔬 View Lab"):
            st.image(
                "lab.jpg",
                caption="Computer Lab",
                use_container_width=True
            )

    with col2:
        if st.button("📚 View Library"):
            st.image(
                "library.jpg",
                caption="College Library",
                use_container_width=True
            )

    with col3:
        if st.button("🏠 View Hostel"):
            st.image(
                "hostel.jpg",
                caption="College Hostel",
                use_container_width=True
            )

# ================= CHAT HISTORY =================
for msg in st.session_state.messages:

    with st.chat_message(msg["role"]):

        st.write(msg["content"])

        if (
            msg["role"] == "assistant"
            and "Campus Facilities" in msg["content"]
        ):
            show_facility_images()

# ================= USER INPUT =================
prompt = st.chat_input(
    "Ask about courses, fees, facilities..."
)

if prompt:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt
        }
    )

    save_chat(
        st.session_state.session_id,
        st.session_state.user_name,
        "user",
        prompt
    )

    response = bot.get_response(prompt)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": response
        }
    )

    save_chat(
        st.session_state.session_id,
        st.session_state.user_name,
        "assistant",
        response
    )

    st.rerun()