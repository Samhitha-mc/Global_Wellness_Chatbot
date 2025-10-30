import streamlit as st
import jwt
import time
from langdetect import detect
import json
import matplotlib.pyplot as plt


# CONFIG
SECRET_KEY = "mysecret"
ADMIN_EMAIL = "admin@gmail.com"
ADMIN_PASSWORD = "admin123"


if "users" not in st.session_state:
    st.session_state.users = {}
if "feedback_list" not in st.session_state:
    st.session_state.feedback_list = []  # each: {email, query, response, feedback}
if "query_count" not in st.session_state:
    st.session_state.query_count = 0
if "english_responses" not in st.session_state:
    st.session_state.english_responses = {
        "fever": [
            "Keep yourself hydrated.",
            "Take adequate rest.",
            "You may take paracetamol if needed.",
            "Disclaimer: Consult a doctor if fever persists."
        ],
        "cold": [
            "Stay warm and drink fluids.",
            "Consider steam inhalation.",
            "Disclaimer: Consult a doctor if symptoms last more than 3 days."
        ],
        "headache": [
            "Drink water and rest.",
            "Avoid screen time.",
            "Disclaimer: Consult a doctor if it’s severe or frequent."
        ],
        "cough": [
            "Stay hydrated with warm fluids.",
            "Avoid cold drinks.",
            "Steam inhalation may help.",
            "Disclaimer: Consult a doctor if cough lasts longer than 2 weeks."
        ],
    }
if "hindi_responses" not in st.session_state:
    st.session_state.hindi_responses = {
        "बुखार": [
            "पर्याप्त पानी पिएं।",
            "आराम करें।",
            "आवश्यक हो तो पैरासिटामोल लें।",
            "अगर बुखार बना रहे तो डॉक्टर से संपर्क करें।"
        ],
        "सर्दी": [
            "गर्म रहें और तरल पदार्थ पिएं।",
            "भाप लें।",
            "यदि लक्षण 3 दिनों से अधिक रहें, तो डॉक्टर से मिलें।"
        ],
        "सिरदर्द": [
            "पानी पिएं और आराम करें।",
            "स्क्रीन समय से बचें।",
            "अगर सिरदर्द बार-बार या तेज़ है, तो डॉक्टर से सलाह लें।"
        ],
        "खांसी": [
            "गर्म तरल पदार्थ पिएं।",
            "ठंडे पेय से बचें।",
            "भाप लेना मदद कर सकता है।",
            "अगर खांसी 2 सप्ताह से अधिक बनी रहे, तो डॉक्टर से संपर्क करें।"
        ],
    }


st.markdown(
    """
    <style>
    .stApp { background-color: #e6e6fa; }
    </style>
    """,
    unsafe_allow_html=True
)


def create_token(email):
    payload = {"email": email, "time": time.time()}
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

# USER AUTH PAGE

def user_auth_page():
    st.title("User ")
    choice = st.radio("Select option", ["Login", "Register"])

    if choice == "Register":
        name = st.text_input("Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Register"):
            if email in st.session_state.users:
                st.warning("User already exists!")
            else:
                st.session_state.users[email] = {
                    "name": name,
                    "email": email,
                    "password": password,
                    "age": None,
                    "language": None
                }
                st.success("Registered successfully! Please login now.")
    else:
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if email in st.session_state.users and st.session_state.users[email]["password"] == password:
                st.session_state.current_user = email
                st.session_state.current_page = "UserMenu"
                st.rerun()
            else:
                st.error("Invalid credentials")


# CHATBOT RESPONSE

def chatbot_response(query):
    try:
        lang = detect(query)
    except:
        lang = "en"

    st.session_state.query_count += 1

    # Hindi
    if lang == "hi":
        for key, value in st.session_state.hindi_responses.items():
            if key in query:
                return value
        return ["क्षमा करें, मैं इस प्रश्न को समझ नहीं पाई।"]

    # English
    query = query.lower()
    for key, value in st.session_state.english_responses.items():
        if key in query:
            return value
    return ["Sorry, I don’t understand your query."]


# USER MENU

def user_menu():
    st.title("Welcome User")
    st.subheader("Choose an option:")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Ask a Query"):
            st.session_state.current_page = "UserDashboard"
            st.rerun()
    with col2:
        if st.button("Profile"):
            st.session_state.current_page = "UserProfile"
            st.rerun()
    st.markdown("---")
    if st.button("Logout"):
        st.session_state.current_page = "Home"
        st.rerun()

# =====================
# USER PROFILE
# =====================
def user_profile():
    st.title("User Profile")
    user = st.session_state.users[st.session_state.current_user]

    st.write("### Current Profile (Before Update):")
    st.json(user)

    name = st.text_input("Name", value=user["name"])
    email = st.text_input("Email", value=user["email"], disabled=True)
    password = st.text_input("Password", value=user["password"])
    age = st.selectbox("Age", ["Select", "18-25", "26-35", "36-50", "50+"], 
                       index=0 if not user["age"] else ["Select", "18-25", "26-35", "36-50", "50+"].index(user["age"]))
    language = st.selectbox("Preferred Language", ["Select", "English", "Hindi"], 
                            index=0 if not user["language"] else ["Select", "English", "Hindi"].index(user["language"]))

    if st.button("Update Profile"):
        user["name"] = name
        user["password"] = password
        user["age"] = None if age == "Select" else age
        user["language"] = None if language == "Select" else language
        st.session_state.users[email] = user
        st.success("Profile updated successfully!")
        st.write("### Updated Profile:")
        st.json(user)

    st.markdown("---")
    if st.button("⬅️ Back"):
        st.session_state.current_page = "UserMenu"
        st.rerun()

# =====================
# USER DASHBOARD (Chat + Feedback)
# =====================
def user_dashboard():
    st.title("Global Wellnss Chatbot")
    st.subheader("Ask your query (English or Hindi):")

    query = st.text_input("Your Query:")
    if st.button("Ask"):
        if query.strip() != "":
            response = chatbot_response(query)
            st.write("**Bot Response:**")
            for line in response:
                st.success(line)

            st.session_state.feedback_list.append({
                "email": st.session_state.current_user,
                "query": query,
                "response": response,
                "feedback": None
            })
            st.session_state.last_feedback_index = len(st.session_state.feedback_list) - 1
        else:
            st.warning("Please enter a query.")

    if "last_feedback_index" in st.session_state:
        idx = st.session_state.last_feedback_index
        if idx is not None and idx < len(st.session_state.feedback_list):
            st.write("### Was this response helpful?")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("👍 Yes", key="yes"):
                    st.session_state.feedback_list[idx]["feedback"] = "positive"
                    st.success("✅ Thank you for your positive feedback!")
            with c2:
                if st.button("👎 No", key="no"):
                    st.session_state.feedback_list[idx]["feedback"] = "negative"
                    st.error("❌ Thank you for your feedback!")

    st.markdown("---")
    if st.button("⬅️ Back"):
        st.session_state.current_page = "UserMenu"
        st.rerun()

# =====================
# ADMIN DASHBOARD
# =====================
def admin_dashboard():
    st.title("Admin Dashboard")

    total_users = len(st.session_state.users)
    total_queries = st.session_state.query_count
    total_feedback = len([f for f in st.session_state.feedback_list if f["feedback"]])
    positive_count = len([f for f in st.session_state.feedback_list if f["feedback"] == "positive"])
    negative_count = len([f for f in st.session_state.feedback_list if f["feedback"] == "negative"])

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Users", total_users)
    c2.metric("Total Queries", total_queries)
    c3.metric("Feedback Count", total_feedback)

    st.markdown("---")
    if st.button("View Feedback Chart"):
        if total_feedback > 0:
            labels = ['Positive', 'Negative']
            sizes = [positive_count, negative_count]
            fig, ax = plt.subplots()
            ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
            ax.axis('equal')
            st.pyplot(fig)
        else:
            st.info("No feedback available yet.")

    st.markdown("---")
    st.subheader("Registered Users")
    with st.expander("Click to view all users"):
        if total_users == 0:
            st.info("No users yet.")
        else:
            for email, details in st.session_state.users.items():
                st.write(f"- {details['name']} ({email})")

    st.markdown("---")
    st.subheader("Conversations & Feedback")
    if not st.session_state.feedback_list:
        st.info("No feedback yet.")
    else:
        for i, fb in enumerate(st.session_state.feedback_list):
            with st.expander(f"Conversation {i+1} - {fb['email']}"):
                st.write(f"**User Query:** {fb['query']}")
                st.write("**Bot Response:**")
                for line in fb["response"]:
                    st.write(f"- {line}")
                st.write(f"**Feedback:** {fb['feedback']}")

    st.markdown("---")
    st.subheader("Knowledge Base")
    with st.expander("View Existing Topics"):
        for topic, responses in st.session_state.english_responses.items():
            st.write(f"**{topic.capitalize()}** →")
            for r in responses:
                st.write(f"- {r}")

    new_topic = st.text_input("Add new topic (English keyword)")
    new_response = st.text_area("Response")
    if st.button("Add Topic"):
        if new_topic and new_response:
            topic = new_topic.lower()
            if topic in st.session_state.english_responses:
                st.session_state.english_responses[topic].append(new_response)
            else:
                st.session_state.english_responses[topic] = [new_response]
            st.success(f"Added / updated topic: {topic}")
            st.rerun()  # instantly refresh to show update
        else:
            st.warning("Please fill both fields.")

    if st.button("Logout Admin"):
        st.session_state.current_page = "Home"
        st.rerun()

# =====================
# ADMIN LOGIN
# =====================
def admin_login_page():
    st.title("Admin Login")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Login as Admin"):
        if email == ADMIN_EMAIL and password == ADMIN_PASSWORD:
            st.session_state.current_page = "AdminDashboard"
            st.rerun()
        else:
            st.error("Invalid Admin credentials!")

    if st.button("⬅️ Back"):
        st.session_state.current_page = "Home"
        st.rerun()

# =====================
# HOME PAGE
# =====================
def home_page():
    st.title("Global Wellness Chatbot")
    st.subheader("Choose your role")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Login as User"):
            st.session_state.current_page = "UserAuth"
            st.rerun()
    with col2:
        if st.button("Login as Admin"):
            st.session_state.current_page = "AdminLogin"
            st.rerun()

# =====================
# ROUTER
# =====================
if "current_page" not in st.session_state:
    st.session_state.current_page = "Home"

if st.session_state.current_page == "Home":
    home_page()
elif st.session_state.current_page == "UserAuth":
    user_auth_page()
elif st.session_state.current_page == "UserMenu":
    user_menu()
elif st.session_state.current_page == "UserProfile":
    user_profile()
elif st.session_state.current_page == "UserDashboard":
    user_dashboard()
elif st.session_state.current_page == "AdminLogin":
    admin_login_page()
elif st.session_state.current_page == "AdminDashboard":
    admin_dashboard()