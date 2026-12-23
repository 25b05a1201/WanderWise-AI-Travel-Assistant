
import os
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from groq import Groq

# ==================================================
# CONFIGURATION
# ==================================================

load_dotenv()

st.set_page_config(
    page_title="WanderWise | Travel Assistant",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# API configuration: supports local .env and Streamlit Cloud Secrets
try:
    secret_api_key = st.secrets.get("GROQ_API_KEY", "")
    secret_model = st.secrets.get("GROQ_MODEL", "")
except Exception:
    secret_api_key = ""
    secret_model = ""

API_KEY = os.getenv("GROQ_API_KEY") or secret_api_key
MODEL = (
    os.getenv("GROQ_MODEL")
    or secret_model
    or "openai/gpt-oss-120b"
)


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #f5f7fc;
    color: #17233c;
}

.block-container {
    max-width: 1250px;
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

header[data-testid="stHeader"] {
    background: transparent;
}

#MainMenu, footer {
    visibility: hidden;
}

/* Brand */

.nav-title {
    font-size: 28px;
    font-weight: 800;
    color: #172d54;
}

.nav-title span {
    color: #3689e8;
}

.nav-subtitle {
    color: #74829a;
    font-size: 12px;
    margin-top: -5px;
}

/* Hero */

.hero {
    background: linear-gradient(115deg, #122b52, #2366a8, #48a5cf);
    padding: 55px 45px;
    border-radius: 22px;
    color: white;
    margin: 20px 0 28px 0;
}

.hero h1 {
    font-family: 'Playfair Display', serif;
    font-size: 46px;
    line-height: 1.2;
    color: white;
    margin-bottom: 12px;
}

.hero p {
    color: #e3efff;
    font-size: 16px;
    max-width: 650px;
}

.hero-tag {
    background: rgba(255,255,255,0.16);
    display: inline-block;
    padding: 7px 15px;
    border-radius: 30px;
    font-size: 12px;
    margin-bottom: 15px;
}

/* Section headings */

.section-title {
    font-size: 25px;
    font-weight: 800;
    color: #1c3153;
    margin: 28px 0 5px 0;
}

.section-subtitle {
    color: #78869c;
    font-size: 14px;
    margin-bottom: 18px;
}

/* Cards */

.info-card, .destination-card {
    background: white;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #e7edf5;
    box-shadow: 0 5px 18px rgba(25, 50, 90, 0.05);
    margin-bottom: 15px;
}

.info-card {
    min-height: 145px;
}

.info-card h3, .destination-card h3 {
    color: #203858;
    font-size: 18px;
    margin-bottom: 8px;
}

.info-card p, .destination-card p {
    color: #718096;
    font-size: 13px;
    line-height: 1.6;
}

.info-icon {
    font-size: 27px;
    margin-bottom: 10px;
}

/* Buttons */

.stButton > button {
    border-radius: 10px;
    border: none;
    background: #2878c7;
    color: white;
    font-weight: 700;
    padding: 10px 20px;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #155b9e;
    color: white;
    border: none;
}

/* Inputs */

.stTextInput input,
.stTextArea textarea,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 10px;
}

.stTextInput label,
.stTextArea label,
.stNumberInput label,
.stSelectbox label {
    font-weight: 600;
    color: #263e60;
}

/* Footer */

.footer {
    text-align: center;
    padding: 25px 10px;
    color: #8290a5;
    font-size: 12px;
    border-top: 1px solid #e5eaf2;
    margin-top: 45px;
}

.footer strong {
    color: #2878c7;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# SESSION STATE
# ==================================================

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "messages" not in st.session_state:
    st.session_state.messages = []

if "packing_items" not in st.session_state:
    st.session_state.packing_items = [
        "Clothes",
        "Travel documents",
        "Phone charger",
        "Toiletries",
        "Medicines",
        "Water bottle",
        "Headphones",
        "Sunglasses"
    ]

if "selected_destination" not in st.session_state:
    st.session_state.selected_destination = ""


# ==================================================
# GROQ AI FUNCTIONS
# ==================================================

def get_groq_client():

    if not API_KEY:
        return None

    return Groq(api_key=API_KEY)


def ask_groq(prompt):

    client = get_groq_client()

    if client is None:
        return "Please configure your GROQ_API_KEY in your .env file or Streamlit Cloud Secrets."

    try:

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": """
                    You are WanderWise, a friendly AI travel assistant.

                    Help users with:
                    - Travel destinations
                    - Trip itineraries
                    - Travel budgets
                    - Food recommendations
                    - Transportation suggestions
                    - Packing tips

                    Give simple, organized and practical answers.
                    Never claim to have verified live prices, availability
                    or completed bookings.
                    """
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=1500
        )

        return response.choices[0].message.content

    except Exception as error:

        return (
            "Unable to generate a response. "
            "Please check your API key, model name and internet connection.\n\n"
            f"Error: {error}"
        )


# ==================================================
# HEADER AND NAVIGATION
# ==================================================

header_left, header_right = st.columns([3, 2])

with header_left:

    st.markdown("""
    <div class="nav-title">✈️ Wander<span>Wise</span></div>
    <div class="nav-subtitle">DISCOVER MORE. TRAVEL SMARTER.</div>
    """, unsafe_allow_html=True)

with header_right:

    pages = [
        "Home",
        "Explore",
        "Trip Planner",
        "Budget",
        "Packing",
        "AI Chat"
    ]

    selected_page = st.selectbox(
        "Navigate",
        pages,
        index=pages.index(st.session_state.page),
        label_visibility="collapsed"
    )

    st.session_state.page = selected_page

st.markdown("---")


# ==================================================
# HOME PAGE
# ==================================================

if st.session_state.page == "Home":

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">🌍 YOUR PERSONAL AI TRAVEL COMPANION</div>
        <h1>Every journey begins<br>with a dream.</h1>
        <p>
            Discover amazing destinations, plan memorable trips,
            manage your travel budget and explore the world with
            your AI-powered travel assistant.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">Your Travel Toolkit</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Everything you need for a smoother travel experience.</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    cards = [
        ("🗺️", "Explore Destinations", "Discover beautiful destinations around the world."),
        ("📅", "Smart Trip Planner", "Generate personalized travel itineraries."),
        ("💰", "Budget Manager", "Estimate your travel expenses."),
        ("🎒", "Packing Checklist", "Organize your travel essentials."),
        ("🤖", "AI Travel Assistant", "Ask travel questions and get suggestions."),
        ("✨", "Personalized Ideas", "Find recommendations based on your interests.")
    ]

    for index, card in enumerate(cards):

        with [col1, col2, col3][index % 3]:

            if index == 3:
                st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)

            st.markdown(f"""
            <div class="info-card">
                <div class="info-icon">{card[0]}</div>
                <h3>{card[1]}</h3>
                <p>{card[2]}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">Popular Destinations</div>',
        unsafe_allow_html=True
    )

    destinations = [
        ("🗼", "Paris, France", "Romantic streets and iconic landmarks."),
        ("🏔️", "Switzerland", "Mountains, lakes and scenic trains."),
        ("🏯", "Kyoto, Japan", "Traditional temples and gardens."),
        ("🌊", "Bali, Indonesia", "Tropical beaches and nature.")
    ]

    cols = st.columns(4)

    for col, destination in zip(cols, destinations):

        with col:

            st.markdown(f"""
            <div class="destination-card">
                <div style="font-size:32px">{destination[0]}</div>
                <h3>{destination[1]}</h3>
                <p>{destination[2]}</p>
            </div>
            """, unsafe_allow_html=True)

    if st.button("Start Planning Your Trip →"):

        st.session_state.page = "Trip Planner"
        st.rerun()


# ==================================================
# EXPLORE PAGE
# ==================================================

elif st.session_state.page == "Explore":

    st.markdown(
        '<div class="section-title">🌍 Explore Destinations</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Find your next favourite travel destination.</div>',
        unsafe_allow_html=True
    )

    destination_data = [
        ("🗼", "Paris, France", "Culture, architecture and romance", "Europe"),
        ("🏔️", "Switzerland", "Mountains, lakes and scenic views", "Europe"),
        ("🏯", "Japan", "Technology, temples and traditions", "Asia"),
        ("🏝️", "Bali, Indonesia", "Beaches, nature and relaxation", "Asia"),
        ("🌆", "Dubai, UAE", "Shopping and modern architecture", "Middle East"),
        ("🏛️", "Rome, Italy", "History, food and ancient landmarks", "Europe"),
        ("🌸", "Seoul, South Korea", "Culture, shopping and entertainment", "Asia"),
        ("🌉", "New York, USA", "City life and museums", "North America")
    ]

    region = st.selectbox(
        "Filter by region",
        ["All", "Asia", "Europe", "Middle East", "North America"]
    )

    filtered = [
        d for d in destination_data
        if region == "All" or d[3] == region
    ]

    for i in range(0, len(filtered), 2):

        cols = st.columns(2)

        for j, col in enumerate(cols):

            if i + j < len(filtered):

                d = filtered[i + j]

                with col:

                    st.markdown(f"""
                    <div class="destination-card">
                        <div style="font-size:32px">{d[0]}</div>
                        <h3>{d[1]}</h3>
                        <p>{d[2]}</p>
                    </div>
                    """, unsafe_allow_html=True)

                    if st.button(
                        f"Plan a trip to {d[1]}",
                        key=f"destination_{i}_{j}"
                    ):

                        st.session_state.selected_destination = d[1]
                        st.session_state.page = "Trip Planner"
                        st.rerun()


# ==================================================
# TRIP PLANNER
# ==================================================

elif st.session_state.page == "Trip Planner":

    st.markdown(
        '<div class="section-title">📅 AI Trip Planner</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Create a travel itinerary that matches your interests.</div>',
        unsafe_allow_html=True
    )

    with st.form("trip_form"):

        destination = st.text_input(
            "Where do you want to travel?",
            value=st.session_state.selected_destination,
            placeholder="Example: Paris, Japan, Goa"
        )

        col1, col2 = st.columns(2)

        with col1:

            days = st.number_input(
                "Number of days",
                min_value=1,
                max_value=30,
                value=5
            )

        with col2:

            budget = st.selectbox(
                "Travel budget",
                ["Budget-friendly", "Moderate", "Luxury"]
            )

        interests = st.multiselect(
            "Your interests",
            [
                "Adventure",
                "Nature",
                "Food",
                "Shopping",
                "Culture",
                "History",
                "Photography",
                "Relaxation"
            ],
            default=["Nature", "Food"]
        )

        travel_with = st.selectbox(
            "Who are you travelling with?",
            ["Solo", "Friends", "Family", "Partner"]
        )

        submitted = st.form_submit_button(
            "✨ Generate My Itinerary",
            use_container_width=True
        )

    if submitted:

        if not destination.strip():

            st.warning("Please enter a destination.")

        else:

            prompt = f"""
            Create a practical {days}-day travel itinerary for {destination}.

            Budget: {budget}
            Interests: {', '.join(interests)}
            Travelling with: {travel_with}

            Include:
            1. Introduction to the destination.
            2. Day-by-day itinerary.
            3. Morning, afternoon and evening activities.
            4. Local food suggestions.
            5. Transportation tips.
            6. Useful travel tips.
            7. Approximate budget guidance.

            Mention that prices and opening hours should be verified.
            Use clear headings and bullet points.
            """

            with st.spinner("Creating your personalized travel plan..."):

                result = ask_groq(prompt)

            st.markdown("### Your Personalized Itinerary")
            st.markdown(result)


# ==================================================
# BUDGET PAGE
# ==================================================

elif st.session_state.page == "Budget":

    st.markdown(
        '<div class="section-title">💰 Travel Budget Calculator</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Estimate your trip expenses before you travel.</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:

        transport = st.number_input(
            "Transportation cost (₹)",
            min_value=0,
            value=3000,
            step=500
        )

        accommodation = st.number_input(
            "Accommodation cost (₹)",
            min_value=0,
            value=5000,
            step=500
        )

        food = st.number_input(
            "Food expenses (₹)",
            min_value=0,
            value=2500,
            step=500
        )

    with col2:

        activities = st.number_input(
            "Activities and sightseeing (₹)",
            min_value=0,
            value=2000,
            step=500
        )

        shopping = st.number_input(
            "Shopping (₹)",
            min_value=0,
            value=1000,
            step=500
        )

        other = st.number_input(
            "Other expenses (₹)",
            min_value=0,
            value=500,
            step=500
        )

    total = (
        transport + accommodation + food
        + activities + shopping + other
    )

    st.markdown("---")

    st.metric(
        "Total Estimated Budget",
        f"₹{total:,.0f}"
    )

    st.markdown("### Expense Breakdown")

    chart_data = pd.DataFrame({
        "Category": [
            "Transport",
            "Accommodation",
            "Food",
            "Activities",
            "Shopping",
            "Other"
        ],
        "Amount": [
            transport,
            accommodation,
            food,
            activities,
            shopping,
            other
        ]
    })

    if total > 0:

        chart_data = chart_data[
            chart_data["Amount"] > 0
        ]

        st.bar_chart(
            chart_data.set_index("Category"),
            color="#3689e8"
        )

        st.dataframe(
            chart_data,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("Enter your estimated expenses to see the breakdown.")


# ==================================================
# PACKING CHECKLIST
# ==================================================

elif st.session_state.page == "Packing":

    st.markdown(
        '<div class="section-title">🎒 Travel Packing Checklist</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Keep track of everything you need to pack.</div>',
        unsafe_allow_html=True
    )

    new_item = st.text_input(
        "Add a new item",
        placeholder="Example: Camera, passport, power bank"
    )

    if st.button("＋ Add Item"):

        if new_item.strip():

            if new_item.strip() not in st.session_state.packing_items:

                st.session_state.packing_items.append(
                    new_item.strip()
                )

                st.rerun()

            else:

                st.warning("This item is already in your checklist.")

    st.markdown("---")

    checked_items = []

    for index, item in enumerate(st.session_state.packing_items):

        checked = st.checkbox(
            item,
            key=f"packing_{index}"
        )

        if checked:
            checked_items.append(item)

    total_items = len(st.session_state.packing_items)
    completed = len(checked_items)

    st.markdown("---")

    st.progress(
        completed / total_items if total_items else 0
    )

    st.write(f"**{completed} of {total_items} items packed**")

    if total_items > 0 and completed == total_items:

        st.success("Everything is packed. Have a wonderful journey!")

    if st.button("Reset Checklist"):

        for index in range(total_items):
            st.session_state.pop(f"packing_{index}", None)

        st.rerun()


# ==================================================
# AI CHAT
# ==================================================

elif st.session_state.page == "AI Chat":

    st.markdown(
        '<div class="section-title">🤖 WanderWise AI Assistant</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Ask anything about destinations, itineraries and travel preparation.</div>',
        unsafe_allow_html=True
    )

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_prompt = st.chat_input(
        "Ask me anything about travel..."
    )

    if user_prompt:

        st.session_state.messages.append({
            "role": "user",
            "content": user_prompt
        })

        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):

            with st.spinner("WanderWise is thinking..."):

                client = get_groq_client()

                if client is None:

                    answer = "Please configure your GROQ_API_KEY in your .env file or Streamlit Cloud Secrets."

                else:

                    conversation = [
                        {
                            "role": "system",
                            "content": (
                                "You are WanderWise, a friendly AI travel assistant. "
                                "Provide practical, organized and easy-to-understand "
                                "travel information. Never claim to have verified "
                                "live prices or made bookings."
                            )
                        }
                    ]

                    conversation.extend(
                        st.session_state.messages[-10:]
                    )

                    try:

                        response = client.chat.completions.create(
                            model=MODEL,
                            messages=conversation,
                            temperature=0.7,
                            max_tokens=1500
                        )

                        answer = response.choices[0].message.content

                    except Exception as error:

                        answer = f"Unable to generate a response: {error}"

                st.markdown(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    if st.button("Clear Chat"):

        st.session_state.messages = []
        st.rerun()


# ==================================================
# FOOTER
# ==================================================

st.markdown("""
<div class="footer">
    <strong>✈️ WanderWise</strong>
    <br><br>
    Your Personal AI Travel Companion
    <br>
    Explore the world. Travel smarter. Create memories.
</div>
""", unsafe_allow_html=True)
