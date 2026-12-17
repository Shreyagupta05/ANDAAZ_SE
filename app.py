import streamlit as st


# ==========================================
# ANDAAZ SE - PHASE 1
# Homepage + Cooking Preferences
# ==========================================


# 1. Page Configuration

st.set_page_config(
    page_title="ANDAAZ SE | Taste of Home",
    page_icon="🍲",
    layout="wide",
    initial_sidebar_state="expanded"
)


# 2. Session State
# User ki cooking preferences save rakhenge

if "cooking_preferences" not in st.session_state:
    st.session_state.cooking_preferences = None


# 3. Language Translations

translations = {

    "English": {
        "tagline": "Grandma's taste, now in measurable quantities!",
        "intro": "Preserving family recipes, one memory at a time.",
        "story": "Every Indian family has special recipes that are never properly documented.",
        "problem": "A little turmeric, a handful of coriander, or simply add it by intuition!",
        "solution": "ANDAAZ SE aims to transform traditional cooking knowledge into easy-to-follow recipes.",
        "dish": "Choose Your Dish",
        "mode": "Choose Cooking Mode",
        "start": "Start Cooking Journey",
        "ready": "Your cooking preferences are ready!",
        "next": "Video Upload will be available in Phase 2.",
        "ghar": "Traditional family-style cooking",
        "hostel": "Simple cooking for hostel students"
    },

    "Hindi": {
        "tagline": "दादी के हाथ का स्वाद, अब नाप-तौल के साथ!",
        "intro": "परिवार की रेसिपी और यादों को संजोएं।",
        "story": "हर भारतीय परिवार में कुछ खास रेसिपी होती हैं जो कभी ठीक से लिखी नहीं जातीं।",
        "problem": "थोड़ी हल्दी, एक मुट्ठी धनिया, या बस अंदाज़ से डाल दो!",
        "solution": "अंदाज़ से का उद्देश्य पारंपरिक खाना बनाने के ज्ञान को आसान रेसिपी में बदलना है।",
        "dish": "अपनी डिश चुनें",
        "mode": "कुकिंग मोड चुनें",
        "start": "खाना बनाना शुरू करें",
        "ready": "आपकी कुकिंग सेटिंग्स तैयार हैं!",
        "next": "वीडियो अपलोड की सुविधा फेज़ 2 में आएगी।",
        "ghar": "पारंपरिक घर जैसा खाना",
        "hostel": "हॉस्टल के छात्रों के लिए आसान खाना"
    },

    "Hinglish": {
        "tagline": "Dadi ke haath ka swaad, ab exact grams mein!",
        "intro": "Ghar ki recipes aur memories ko preserve karo.",
        "story": "Har Indian family mein kuch special recipes hoti hain jo kabhi properly likhi nahi jaati.",
        "problem": "Thodi si haldi, ek mutthi dhaniya, ya bas andaaz se daal do!",
        "solution": "ANDAAZ SE traditional cooking knowledge ko simple recipes mein convert karne ke liye banaya ja raha hai.",
        "dish": "Apni Favourite Dish Choose Karo",
        "mode": "Cooking Mode Select Karo",
        "start": "Chalo Cooking Shuru Karein",
        "ready": "Tumhari cooking preferences ready hain!",
        "next": "Video Upload Phase 2 mein available hoga.",
        "ghar": "Bilkul ghar jaisa traditional cooking",
        "hostel": "Hostel students ke liye easy cooking"
    }

}


# 4. Sidebar

with st.sidebar:

    st.title("🍲 ANDAAZ SE")

    st.caption("❤️ Preserving Memories, One Recipe at a Time")

    st.divider()

    language = st.selectbox(
        "🌐 Choose Language",
        ["Hinglish", "Hindi", "English"],
        key="selected_language"
    )

    st.divider()

    st.subheader("👵 Our Mission")

    st.write(
        "Preserve traditional Indian recipes "
        "for future generations."
    )

    st.divider()

    st.subheader("☁️ Our Technology")

    st.write("🐍 Python")
    st.write("🎈 Streamlit")
    st.write("🤖 AI Recipe Understanding (Upcoming)")
    st.write("☁️ AWS Integration (Upcoming)")

    st.divider()

    st.caption("Made with ❤️ in India")


# 5. Language Selection

t = translations[language]


# 6. Main Header

st.title("🍲 ANDAAZ SE")

st.subheader(t["tagline"])

st.write(t["intro"])

st.success(
    "❤️ Not just a recipe. A memory of home."
)

st.divider()


# 7. Emotional Introduction

with st.container(border=True):

    st.header("👵 The Story Behind ANDAAZ SE")

    st.write(t["story"])

    st.warning(t["problem"])

    st.write(t["solution"])


# 8. Features Section

st.divider()

st.header("✨ Why ANDAAZ SE?")

col1, col2, col3 = st.columns(3)


with col1:

    with st.container(border=True):

        st.subheader("🎥 Video to Recipe")

        st.write(
            "Turn traditional cooking videos "
            "into structured recipes."
        )


with col2:

    with st.container(border=True):

        st.subheader("⚖️ Andaaz to Grams")

        st.write(
            "Convert traditional measurements "
            "into practical estimates."
        )


with col3:

    with st.container(border=True):

        st.subheader("🎒 Hostel Mode")

        st.write(
            "Adapt family recipes for "
            "hostel cooking."
        )


# 9. Cooking Preferences

st.divider()

st.header("👩‍🍳 Let's Cook Something Special!")


with st.form("cooking_setup"):

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("🍛 " + t["dish"])

        dish = st.selectbox(
            "Select Recipe",
            [
                "Gajar Halwa",
                "Rajma Chawal",
                "Poha",
                "Kadhai Paneer"
            ]
        )

    with col2:

        st.subheader("🏠 " + t["mode"])

        mode = st.radio(
            "Cooking Style",
            [
                "Ghar Mode",
                "Hostel Mode"
            ]
        )

    submitted = st.form_submit_button(
        "✨ " + t["start"],
        type="primary",
        use_container_width=True
    )


# 10. Save Cooking Preferences

if submitted:

    st.session_state.cooking_preferences = {
        "dish": dish,
        "mode": mode,
        "language": language
    }


# 11. Display Selection

if st.session_state.cooking_preferences:

    preferences = st.session_state.cooking_preferences

    st.success("✅ " + t["ready"])

    with st.container(border=True):

        st.subheader("🍲 Your Cooking Setup")

        st.write(
            "**Selected Dish:**",
            preferences["dish"]
        )

        st.write(
            "**Cooking Mode:**",
            preferences["mode"]
        )

        st.write(
            "**Language:**",
            preferences["language"]
        )

        if preferences["mode"] == "Ghar Mode":

            st.info("🏠 " + t["ghar"])

        else:

            st.info("🎒 " + t["hostel"])

        st.warning("🎥 " + t["next"])


# 12. Privacy Section

st.divider()

st.info(
    "🔒 Privacy First: Record only hands, "
    "ingredients and cooking utensils. "
    "Faces are not required."
)


# 13. Footer

st.divider()

st.caption(
    "❤️ ANDAAZ SE | Preserving Memories, "
    "One Recipe at a Time"
)

st.caption(
    "Built with Python + Streamlit | "
    "AWS Integration Planned"
)