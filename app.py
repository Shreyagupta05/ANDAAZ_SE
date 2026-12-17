import os
import streamlit as st

# Deploy button + 3-dot menu chhupane ke liye
st.markdown("""
<style>
header[data-testid="stHeader"] {visibility: hidden;}
div[data-testid="stToolbar"] {visibility: hidden;}
div[data-testid="stDecoration"] {visibility: hidden;}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)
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
        "next": "Let's preserve your family's special recipe!",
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
        "next": "आइए परिवार की खास रेसिपी संजोएं!",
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
        "next": "Chalo ghar ki special recipe preserve karein!",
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


# ==========================================
# ANDAAZ SE - PHASE 2 (FINAL BUG-FREE)
# Video Upload Module (3 Languages + Warm Theme)
# ==========================================

phase2_translations = {
    "English": {
        "header": "🎥 Step 2: Upload Grandma's Video",
        "privacy_title": "🔒 Privacy Box",
        "privacy_line1": "✅ Hands + Kadhai Only",
        "privacy_line2": "• No Face Needed",
        "privacy_line3": "• You can turn Mic Off",
        "mic_toggle": "🎙️ Mic ON / OFF",
        "mic_on_msg": "🎙️ Mic ON: AI will listen to Grandma's voice to understand her andaaz.",
        "mic_off_msg": "🔇 Mic OFF: Audio stays muted — only hands and kadhai video will play.",
        "uploader": "📤 Upload Grandma's cooking video (.mp4 or .mov)",
        "demo_btn": "🎬 Use Demo Video",
        "upload_success": "✅ Video uploaded successfully:",
        "preview": "▶️ Video Preview:",
        "demo_success": "Demo Mode ON! Grandma says - Add a little turmeric...",
        "demo_info": "📹 Sample Clip Ready: Hands + Kadhai Demo (Ready for Phase 3 Transcribe!)",
        "ready_status": "✅ Status: Video is ready — you can move to Phase 3 (Transcribe) now!"
    },
    "Hindi": {
        "header": "🎥 चरण 2: दादी का वीडियो डालें",
        "privacy_title": "🔒 प्राइवेसी बॉक्स",
        "privacy_line1": "✅ सिर्फ हाथ + कड़ाही",
        "privacy_line2": "• चेहरा दिखाने की ज़रूरत नहीं",
        "privacy_line3": "• माइक बंद (Mic Off) कर सकते हैं",
        "mic_toggle": "🎙️ माइक चालू / बंद (Mic ON / OFF)",
        "mic_on_msg": "🎙️ माइक चालू: AI दादी की हिंदी आवाज़ सुनकर सही अंदाज़ समझेगा।",
        "mic_off_msg": "🔇 माइक बंद: ऑडियो म्यूट रहेगा — सिर्फ हाथ और कड़ाही का वीडियो चलेगा।",
        "uploader": "📤 दादी का कुकिंग वीडियो अपलोड करें (.mp4 या .mov)",
        "demo_btn": "🎬 डेमो वीडियो उपयोग करें",
        "upload_success": "✅ वीडियो अपलोड हो गया:",
        "preview": "▶️ वीडियो प्रीव्यू:",
        "demo_success": "डेमो मोड चालू! दादी बोल रही हैं - थोड़ा सा हल्दी डाल दो...",
        "demo_info": "📹 सैंपल क्लिप तैयार: हाथ + कड़ाही डेमो (चरण 3 ट्रांसक्राइब के लिए तैयार!)",
        "ready_status": "✅ स्टेटस: वीडियो तैयार है — अब आप चरण 3 (ट्रांसक्राइब) में जा सकते हैं!"
    },
    "Hinglish": {
        "header": "🎥 Step 2: Dadi ka Video Daalo",
        "privacy_title": "🔒 Privacy Box",
        "privacy_line1": "✅ Sirf Haath + Kadhai",
        "privacy_line2": "• No Face Needed",
        "privacy_line3": "• Mic Off kar sakte ho",
        "mic_toggle": "🎙️ Mic ON / OFF",
        "mic_on_msg": "🎙️ Mic ON: Dadi ki Hindi awaaz sun kar AI andaaz samjhega.",
        "mic_off_msg": "🔇 Mic OFF: Audio muted rahega — sirf haath aur kadhai ka video chalega.",
        "uploader": "📤 Dadi ka cooking video upload karo (.mp4 ya .mov)",
        "demo_btn": "🎬 Demo Video Use Karo",
        "upload_success": "✅ Video upload ho gaya:",
        "preview": "▶️ Video Preview:",
        "demo_success": "Demo Mode ON! Dadi bol rahi hai - Thoda sa haldi daal do...",
        "demo_info": "📹 Sample Clip Ready: Hands + Kadhai Demo (Phase 3 Transcribe ke liye ready!)",
        "ready_status": "✅ Status: Video ready hai — ab Phase 3 (Transcribe) me ja sakte ho!"
    }
}

t2 = phase2_translations[language]

# Phase 2 Session State (Phase 3 yahin se read karega)
if "video_uploaded" not in st.session_state:
    st.session_state["video_uploaded"] = False

if "demo_mode" not in st.session_state:
    st.session_state["demo_mode"] = False

if "video_path" not in st.session_state:
    st.session_state["video_path"] = None

if "video_name" not in st.session_state:
    st.session_state["video_name"] = None

if "last_uploaded_name" not in st.session_state:
    st.session_state["last_uploaded_name"] = None

if "mic_on" not in st.session_state:
    st.session_state["mic_on"] = True

st.divider()

# Warm Indian Theme Header (#FFF8F0 + #8B4513)
st.markdown(
    f"""
    <div style="
        background-color: #FFF8F0;
        border-left: 6px solid #8B4513;
        padding: 12px 18px;
        border-radius: 10px;
        margin-bottom: 16px;
    ">
        <h2 style="margin: 0; color: #8B4513;">{t2['header']}</h2>
    </div>
    """,
    unsafe_allow_html=True
)

upload_col, privacy_col = st.columns([2, 1], gap="large")

# --- RIGHT COLUMN: Privacy Box + Mic ON/OFF Toggle ---
with privacy_col:
    with st.container(border=True):
        st.subheader(t2["privacy_title"])
        st.markdown(
            f"""
            <div style="
                background-color: #FFF8F0;
                border-left: 5px solid #8B4513;
                padding: 12px 14px;
                border-radius: 8px;
                color: #3E2723;
                margin-bottom: 12px;
            ">
                <strong>{t2['privacy_line1']}</strong><br>
                {t2['privacy_line2']}<br>
                {t2['privacy_line3']}
            </div>
            """,
            unsafe_allow_html=True
        )

        # Clean session-state bound toggle (zero warnings)
        mic_on = st.toggle(
            t2["mic_toggle"],
            key="mic_on"
        )

        if mic_on:
            st.caption(t2["mic_on_msg"])
        else:
            st.caption(t2["mic_off_msg"])

# --- LEFT COLUMN: File Uploader + Demo Button + Preview ---
with upload_col:
    uploaded_video = st.file_uploader(
        t2["uploader"],
        type=["mp4", "mov"],
        key="phase2_video_uploader"
    )

    demo_clicked = st.button(
        t2["demo_btn"],
        use_container_width=True,
        key="phase2_demo_btn"
    )

    # Case 1: User ne Demo Video button click kiya
    if demo_clicked:
        st.session_state["demo_mode"] = True
        st.session_state["video_uploaded"] = True
        st.session_state["video_path"] = "DEMO_MODE"
        st.session_state["video_name"] = "demo_dadi_clip.mp4"

    # Case 2: User ne apna video upload kiya
    elif uploaded_video is not None:
        if (not st.session_state["demo_mode"]) or (
            st.session_state["last_uploaded_name"] != uploaded_video.name
        ):
            os.makedirs("uploads", exist_ok=True)
            save_path = os.path.join("uploads", uploaded_video.name)

            with open(save_path, "wb") as f:
                f.write(uploaded_video.getbuffer())

            st.session_state["video_uploaded"] = True
            st.session_state["demo_mode"] = False
            st.session_state["video_path"] = save_path
            st.session_state["video_name"] = uploaded_video.name
            st.session_state["last_uploaded_name"] = uploaded_video.name

    # Case 3: User ne uploaded video hata diya (X dabaa ke) aur Demo Mode off hai
    elif not st.session_state["demo_mode"]:
        st.session_state["video_uploaded"] = False
        st.session_state["video_path"] = None
        st.session_state["video_name"] = None
        st.session_state["last_uploaded_name"] = None

    # --- Output / Preview Display ---
    if st.session_state["demo_mode"]:
        st.success(t2["demo_success"])
        st.info(t2["demo_info"])
    elif (
        st.session_state["video_uploaded"]
        and st.session_state["video_path"]
        and os.path.exists(st.session_state["video_path"])
    ):
        st.success(f"{t2['upload_success']} {st.session_state['video_name']}")
        st.markdown(f"**{t2['preview']}**")
        try:
            st.video(
                st.session_state["video_path"],
                muted=not st.session_state["mic_on"]
            )
        except TypeError:
            st.video(st.session_state["video_path"])

if st.session_state["video_uploaded"]:
    st.caption(t2["ready_status"])


# 13. Footer

st.divider()

st.caption(
    "❤️ ANDAAZ SE | Preserving Memories, "
    "One Recipe at a Time"
)

st.caption(
    "🍲 Made with Love, Inspired by Indian Kitchens ❤️"
)