import json
import os
import random
import re
import string
import urllib.parse
import datetime
import streamlit as st

USERS_FILE = "users_data.json"


# ==========================================
# 1. 3-LANGUAGE LABELS (HINGLISH, HINDI, ENGLISH)
# ==========================================
AUTH_LABELS = {
    "English": {
        "login_title": "🔐 Welcome to ANDAAZ SE — Family Login",
        "login_sub": "Sign in to save recipes, create your Family Group, and share Grandma's recipes.",
        "name_lbl": "👤 Full Name",
        "name_ph": "e.g. Shreya Gupta",
        "phone_lbl": "📱 Phone Number (10 digits)",
        "phone_ph": "e.g. 9876543210",
        "city_lbl": "📍 City",
        "city_ph": "e.g. Indore",
        "fam_mode_lbl": "👨‍👩‍👧‍👦 Family Group",
        "opt_create": "Create New Family",
        "opt_join": "Join Existing Family",
        "code_lbl": "🔑 Family Code",
        "code_ph": "e.g. GUPTA482",
        "login_btn": "✨ Login & Enter Kitchen",
        "err_fields": "Please enter Name, a valid 10-digit Phone Number, and City.",
        "err_code": "Please enter a valid Family Code (min 3 characters).",
        "profile_title": "👩‍🍳 Family Kitchen Profile",
        "lbl_city": "City",
        "lbl_code": "Family Code",
        "lbl_recipes": "Total Recipes",
        "lbl_rating": "Avg Rating",
        "members_title": "Family Members",
        "invite_title": "📲 Invite Sibling / Family on WhatsApp",
        "invite_btn": "💬 Invite on WhatsApp",
        "invite_copy_lbl": "Or copy & send this link:",
        "invite_msg": "Join my family on ANDAAZ SE: https://andaazse.app/join/{code} - to see Grandma's recipes!",
        "logout_btn": "🚪 Logout",
        "sidebar_logged": "Logged in as",
    },
    "Hindi": {
        "login_title": "🔐 अंदाज़ से — फैमिली लॉगिन",
        "login_sub": "रेसिपी सेव करने, फैमिली ग्रुप बनाने और दादी की रेसिपी शेयर करने के लिए लॉगिन करें।",
        "name_lbl": "👤 पूरा नाम",
        "name_ph": "जैसे: श्रेया गुप्ता",
        "phone_lbl": "📱 मोबाइल नंबर (10 अंक)",
        "phone_ph": "जैसे: 9876543210",
        "city_lbl": "📍 शहर",
        "city_ph": "जैसे: इंदौर",
        "fam_mode_lbl": "👨‍👩‍👧‍👦 फैमिली ग्रुप",
        "opt_create": "नया फैमिली ग्रुप बनाएं",
        "opt_join": "मौजूदा फैमिली से जुड़ें",
        "code_lbl": "🔑 फैमिली कोड",
        "code_ph": "जैसे: GUPTA482",
        "login_btn": "✨ लॉगिन करें और किचन खोलें",
        "err_fields": "कृपया नाम, सही 10 अंकों का मोबाइल नंबर और शहर भरें।",
        "err_code": "जुड़ने के लिए सही फैमिली कोड डालें।",
        "profile_title": "👩‍🍳 फैमिली किचन प्रोफाइल",
        "lbl_city": "शहर",
        "lbl_code": "फैमिली कोड",
        "lbl_recipes": "कुल रेसिपी",
        "lbl_rating": "औसत रेटिंग",
        "members_title": "परिवार के सदस्य",
        "invite_title": "📲 भाई-बहन / परिवार को WhatsApp पर बुलाएं",
        "invite_btn": "💬 WhatsApp पर इनवाइट करें",
        "invite_copy_lbl": "या यह मैसेज कॉपी करके भेजें:",
        "invite_msg": "मेरी फैमिली के साथ ANDAAZ SE पर जुड़ें: https://andaazse.app/join/{code} - दादी की रेसिपी देखने के लिए!",
        "logout_btn": "🚪 लॉगआउट",
        "sidebar_logged": "लॉगिन यूज़र",
    },
    "Hinglish": {
        "login_title": "🔐 ANDAAZ SE — Family Login",
        "login_sub": "Apni recipes save karne, Family Group banane aur Dadi ki recipes share karne ke liye login karo.",
        "name_lbl": "👤 Poora Naam",
        "name_ph": "e.g. Shreya Gupta",
        "phone_lbl": "📱 Phone Number (10 digits)",
        "phone_ph": "e.g. 9876543210",
        "city_lbl": "📍 City (Shehar)",
        "city_ph": "e.g. Indore",
        "fam_mode_lbl": "👨‍👩‍👧‍👦 Family Group",
        "opt_create": "Create New Family",
        "opt_join": "Join Existing Family",
        "code_lbl": "🔑 Family Code Daalo",
        "code_ph": "e.g. GUPTA482",
        "login_btn": "✨ Login Karo & Kitchen Kholo",
        "err_fields": "Please Naam, sahi 10-digit Phone Number aur City bharo.",
        "err_code": "Join karne ke liye valid Family Code daalo.",
        "profile_title": "👩‍🍳 Family Kitchen Profile",
        "lbl_city": "City",
        "lbl_code": "Family Code",
        "lbl_recipes": "Total Recipes",
        "lbl_rating": "Avg Rating",
        "members_title": "Family Members",
        "invite_title": "📲 Sibling / Family ko WhatsApp par Invite Karo",
        "invite_btn": "💬 WhatsApp par Share Karo",
        "invite_copy_lbl": "Ya ye invite link copy karke bhejo:",
        "invite_msg": "Join my family on ANDAAZ SE: https://andaazse.app/join/{code} - Dadi ki recipe dekhne ke liye!",
        "logout_btn": "🚪 Logout",
        "sidebar_logged": "Logged in as",
    },
}


# ==========================================
# 2. JSON DATABASE HELPERS (users_data.json)
# ==========================================
def load_users_data():
    """users_data.json se saved users aur family groups padhega."""
    if not os.path.exists(USERS_FILE):
        return {"users": {}, "families": {}}
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict) and "users" in data and "families" in data:
                return data
    except Exception:
        pass
    return {"users": {}, "families": {}}


def save_users_data(data):
    """Users aur family groups ko users_data.json me save karega."""
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _clean_phone(phone):
    """Phone number se sirf digits nikaalega (unique user_id ke liye)."""
    return re.sub(r"\D", "", str(phone or ""))


def generate_family_code(name):
    """User ke surname/name + 3 digits se unique Family Code banayega (jaise GUPTA482)."""
    words = [w for w in re.findall(r"[A-Za-z]+", str(name or "")) if w]
    prefix = (words[-1] if words else "FAM")[:5].upper()
    digits = "".join(random.choices(string.digits, k=3))
    return f"{prefix}{digits}"


def login_or_register_user(name, phone, city, mode="create", family_code_input=""):
    """
    User login/register karega aur Family Group me member add karega.
    Returns: (user_dict, status_type)
    """
    data = load_users_data()
    clean_num = _clean_phone(phone)
    user_id = f"user_{clean_num}"
    existing_user = data["users"].get(user_id)
    now_str = datetime.datetime.now().strftime("%d %b %Y, %I:%M %p")

    if mode == "join":
        fam_code = re.sub(r"[^A-Za-z0-9]", "", str(family_code_input or "")).upper()
        status_type = "joined"
    else:
        # Agar same phone pehle se registered hai to purana family code preserve rakho
        if existing_user and existing_user.get("family_code"):
            fam_code = existing_user["family_code"]
            status_type = "returning"
        else:
            fam_code = generate_family_code(name)
            while fam_code in data["families"]:
                fam_code = generate_family_code(name)
            status_type = "created"

    user_record = {
        "user_id": user_id,
        "name": name.strip(),
        "phone": clean_num,
        "city": city.strip(),
        "family_code": fam_code,
        "joined_at": existing_user.get("joined_at", now_str) if existing_user else now_str,
    }
    data["users"][user_id] = user_record

    # Family group create/update karo
    if fam_code not in data["families"]:
        data["families"][fam_code] = {
            "family_code": fam_code,
            "created_by": name.strip(),
            "created_at": now_str,
            "members": [],
        }

    # Same user duplicate na ho, fresh name/city update karo
    members = [m for m in data["families"][fam_code].get("members", []) if m.get("user_id") != user_id]
    members.append({
        "user_id": user_id,
        "name": name.strip(),
        "city": city.strip(),
    })
    data["families"][fam_code]["members"] = members

    save_users_data(data)
    return user_record, status_type


def get_family_members(family_code):
    """Same family_code ke saare members return karega."""
    data = load_users_data()
    fam = data["families"].get(family_code, {})
    return fam.get("members", [])


def get_whatsapp_invite_data(family_code, language="Hinglish"):
    """WhatsApp share link + copyable invite text return karega."""
    lbl = AUTH_LABELS.get(language, AUTH_LABELS["Hinglish"])
    invite_text = lbl["invite_msg"].format(code=family_code)
    wa_url = f"https://wa.me/?text={urllib.parse.quote(invite_text)}"
    return invite_text, wa_url


# ==========================================
# 3. STREAMLIT UI COMPONENTS (LOGIN + PROFILE + SIDEBAR BADGE)
# ==========================================
def render_login_screen(language="Hinglish"):
    """First Screen Login UI (URL ?join=FAMILYCODE auto-detect ke saath)."""
    lbl = AUTH_LABELS.get(language, AUTH_LABELS["Hinglish"])

    prefill_code = ""
    try:
        q_code = st.query_params.get("join", "")
        if isinstance(q_code, list):
            q_code = q_code[0] if q_code else ""
        prefill_code = str(q_code).strip().upper()
    except Exception:
        pass

    st.markdown(
        f"""
        <div style="
            background-color: #FFF8F0;
            border: 2px solid #8B4513;
            border-radius: 14px;
            padding: 18px 22px;
            margin-bottom: 18px;
        ">
            <h2 style="margin: 0; color: #8B4513;">{lbl['login_title']}</h2>
            <p style="margin: 6px 0 0 0; color: #5D4037;">{lbl['login_sub']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, center_col, _ = st.columns([1, 2, 1])
    with center_col:
        with st.container(border=True):
            name_in = st.text_input(lbl["name_lbl"], placeholder=lbl["name_ph"], key="auth_name")
            phone_in = st.text_input(lbl["phone_lbl"], placeholder=lbl["phone_ph"], key="auth_phone")
            city_in = st.text_input(lbl["city_lbl"], placeholder=lbl["city_ph"], key="auth_city")

            fam_choice = st.radio(
                lbl["fam_mode_lbl"],
                [lbl["opt_create"], lbl["opt_join"]],
                index=1 if prefill_code else 0,
                horizontal=True,
                key="auth_fam_mode",
            )

            is_join = fam_choice == lbl["opt_join"]
            fam_code_in = ""
            if is_join:
                fam_code_in = st.text_input(
                    lbl["code_lbl"],
                    value=prefill_code,
                    placeholder=lbl["code_ph"],
                    key="auth_fam_code",
                )

            if st.button(lbl["login_btn"], type="primary", use_container_width=True, key="auth_submit_btn"):
                clean_num = _clean_phone(phone_in)
                if not name_in.strip() or len(clean_num) < 10 or not city_in.strip():
                    st.error(lbl["err_fields"])
                elif is_join and len(fam_code_in.strip()) < 3:
                    st.error(lbl["err_code"])
                else:
                    user, status_type = login_or_register_user(
                        name=name_in,
                        phone=clean_num,
                        city=city_in,
                        mode="join" if is_join else "create",
                        family_code_input=fam_code_in,
                    )
                    st.session_state["current_user"] = user
                    st.session_state["auth_welcome_status"] = status_type
                    st.rerun()


def render_sidebar_user_badge(user, language="Hinglish"):
    """Sidebar me compact user profile badge + quick logout button."""
    lbl = AUTH_LABELS.get(language, AUTH_LABELS["Hinglish"])
    st.markdown(
        f"""
        <div style="
            background-color: #FFF8F0;
            border-left: 4px solid #8B4513;
            padding: 8px 10px;
            border-radius: 8px;
            margin-bottom: 8px;
            color: #3E2723;
            font-size: 0.9rem;
        ">
            <div style="font-size:0.78rem; color:#8B4513;">{lbl['sidebar_logged']}</div>
            <strong>👤 {user['name']}</strong><br>
            📍 {user['city']} | 🔑 <code>{user['family_code']}</code>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button(lbl["logout_btn"], key="sidebar_logout_btn", use_container_width=True):
        st.session_state["current_user"] = None
        st.rerun()


def render_profile_card(user, recipes_count=0, avg_rating=0.0, language="Hinglish"):
    """Profile Card: Name, City, Total Recipes, Avg Rating, Family Members, WhatsApp Invite."""
    lbl = AUTH_LABELS.get(language, AUTH_LABELS["Hinglish"])
    fam_code = user.get("family_code", "FAM001")
    members = get_family_members(fam_code)
    invite_text, wa_url = get_whatsapp_invite_data(fam_code, language=language)

    with st.container(border=True):
        top_l, top_r = st.columns([3, 1])
        with top_l:
            st.subheader(f"{lbl['profile_title']}: {user['name']}")
            st.caption(f"📍 **{lbl['lbl_city']}:** {user['city']}  |  🔑 **{lbl['lbl_code']}:** `{fam_code}`")
        with top_r:
            if st.button(lbl["logout_btn"], key="profile_logout_btn", use_container_width=True):
                st.session_state["current_user"] = None
                st.rerun()

        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric(f"🍲 {lbl['lbl_recipes']}", recipes_count)
        with m2:
            rating_disp = f"{avg_rating:.1f} ⭐" if avg_rating > 0 else "—"
            st.metric(f"⭐ {lbl['lbl_rating']}", rating_disp)
        with m3:
            st.metric(f"👨‍👩‍👧‍👦 {lbl['members_title']}", len(members))

        if members:
            pills_html = "".join(
                f'<span style="background:#FFF8F0; border:1px solid #8B4513; color:#8B4513; '
                f'padding:4px 10px; border-radius:14px; margin:0 8px 6px 0; display:inline-block; font-size:0.88rem;">'
                f'👤 {m["name"]} ({m["city"]})</span>'
                for m in members
            )
            st.markdown(pills_html, unsafe_allow_html=True)

        st.divider()
        st.markdown(f"**{lbl['invite_title']}**")
        inv_c1, inv_c2 = st.columns([1, 2])
        with inv_c1:
            st.link_button(lbl["invite_btn"], wa_url, type="primary", use_container_width=True)
        with inv_c2:
            st.caption(lbl["invite_copy_lbl"])
            st.code(invite_text, language="text")