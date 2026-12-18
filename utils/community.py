import json
import os
import uuid
import datetime
import streamlit as st

COMMUNITY_FILE = "community_data.json"


# ==========================================
# 1. 3-LANGUAGE LABELS (HINGLISH, HINDI, ENGLISH)
# ==========================================
COMM_LABELS = {
    "English": {
        "header": "🤝 Family Recipe Community & Grandma Tips",
        "dadi_week_title": "🏆 Dadi of the Week",
        "filter_lbl": "🔍 Filter Feed:",
        "f_all": "All Visible",
        "f_family": "🔒 My Family Only",
        "f_public": "🌍 Public",
        "share_title": "✨ Share a Recipe / Grandma's Secret Tip",
        "dadi_lbl": "👵 Grandma / Author Name",
        "dadi_ph": "e.g. Shanta Dadi",
        "dish_lbl": "🍲 Dish Name",
        "tip_lbl": "💬 Recipe / Grandma's Secret Tip",
        "tip_ph": "e.g. Roast carrots slowly in ghee before adding milk!",
        "vis_lbl": "🔐 Privacy Mode",
        "vis_public": "🌍 Public (Everyone)",
        "vis_private": "🔒 Private (My Family Only)",
        "share_btn": "❤️ Share with Community",
        "err_empty": "⚠️ Please fill both Grandma/Author Name and Secret Tip!",
        "share_success": "🎉 Shared successfully and saved to community!",
        "badge_private": "🔒 Family Private",
        "badge_public": "🌍 Public",
        "rate_lbl": "Rate (1-5 ⭐)",
        "rate_btn": "⭐ Rate",
        "rated_msg": "✅ Rating saved!",
        "comments_lbl": "💬 Comments",
        "comment_ph": "Write a sweet comment...",
        "comment_btn": "Post",
        "no_posts": "No recipes in this filter yet — share the first one above!",
    },
    "Hindi": {
        "header": "🤝 फैमिली रेसिपी कम्युनिटी और दादी के नुस्खे",
        "dadi_week_title": "🏆 इस हफ्ते की बेस्ट दादी (Dadi of the Week)",
        "filter_lbl": "🔍 फीड फ़िल्टर करें:",
        "f_all": "सभी रेसिपी",
        "f_family": "🔒 सिर्फ मेरा परिवार",
        "f_public": "🌍 पब्लिक",
        "share_title": "✨ अपनी रेसिपी या दादी का सीक्रेट टिप शेयर करें",
        "dadi_lbl": "👵 दादी / नानी या आपका नाम",
        "dadi_ph": "जैसे: शांता दादी",
        "dish_lbl": "🍲 डिश का नाम",
        "tip_lbl": "💬 रेसिपी / दादी का सीक्रेट टिप",
        "tip_ph": "जैसे: दूध डालने से पहले गाजर को घी में धीमी आंच पर भूनें!",
        "vis_lbl": "🔐 प्राइवेसी मोड",
        "vis_public": "🌍 पब्लिक (सबके लिए)",
        "vis_private": "🔒 प्राइवेट (सिर्फ मेरे परिवार के लिए)",
        "share_btn": "❤️ कम्युनिटी में शेयर करें",
        "err_empty": "⚠️ कृपया दादी का नाम और सीक्रेट टिप दोनों भरें!",
        "share_success": "🎉 आपकी रेसिपी कम्युनिटी में सेव और शेयर हो गई!",
        "badge_private": "🔒 फैमिली प्राइवेट",
        "badge_public": "🌍 पब्लिक",
        "rate_lbl": "रेटिंग दें (1-5 ⭐)",
        "rate_btn": "⭐ रेट करें",
        "rated_msg": "✅ रेटिंग सेव हो गई!",
        "comments_lbl": "💬 कमेंट्स",
        "comment_ph": "अपना कमेंट लिखें...",
        "comment_btn": "पोस्ट करें",
        "no_posts": "इस फ़िल्टर में अभी कोई रेसिपी नहीं है — ऊपर पहली रेसिपी शेयर करें!",
    },
    "Hinglish": {
        "header": "🤝 Family Recipe Community & Dadi Tips",
        "dadi_week_title": "🏆 Dadi of the Week",
        "filter_lbl": "🔍 Feed Filter Karo:",
        "f_all": "Sab Dikhao",
        "f_family": "🔒 Sirf Meri Family",
        "f_public": "🌍 Public",
        "share_title": "✨ Apni Recipe ya Dadi ki Secret Tip Share Karo",
        "dadi_lbl": "👵 Dadi / Nani ya Aapka Naam",
        "dadi_ph": "e.g. Shanta Dadi",
        "dish_lbl": "🍲 Dish ka Naam",
        "tip_lbl": "💬 Recipe / Dadi ka Secret Tip",
        "tip_ph": "e.g. Doodh daalne se pehle gajar ko ghee me dheemi aanch par bhuno!",
        "vis_lbl": "🔐 Privacy Mode",
        "vis_public": "🌍 Public (Sabke Liye)",
        "vis_private": "🔒 Private (Sirf Meri Family)",
        "share_btn": "❤️ Share with Community",
        "err_empty": "⚠️ Please Dadi ka naam aur Secret Tip dono bharo!",
        "share_success": "🎉 Dadi ki recipe community me save aur share ho gayi!",
        "badge_private": "🔒 Family Private",
        "badge_public": "🌍 Public",
        "rate_lbl": "Rating Do (1-5 ⭐)",
        "rate_btn": "⭐ Rate",
        "rated_msg": "✅ Rating save ho gayi!",
        "comments_lbl": "💬 Comments",
        "comment_ph": "Apna comment likho...",
        "comment_btn": "Post",
        "no_posts": "Is filter me abhi koi recipe nahi hai — upar pehli recipe share karo!",
    },
}


# ==========================================
# 2. JSON PERSISTENCE (community_data.json)
# ==========================================
def _starter_posts():
    """Pehli baar community_data.json banate waqt kuch clean public starter posts."""
    return [
        {
            "post_id": "seed_1",
            "user_id": "seed_u1",
            "author_name": "Kamla Dadi",
            "city": "Indore",
            "family_code": "PUBLIC",
            "dish": "Indori Poha",
            "tip": "Poha dhokar 5 minute chhod do aur thodi si cheeni + jeeravan zaroor daalna!",
            "visibility": "Public",
            "likes": 42,
            "liked_by": [],
            "ratings": [5, 5, 5, 4],
            "comments": [{"by": "Aarav (Indore)", "text": "Ekdum market jaisa bana!"}],
            "created_at": "18 Dec 2026",
        },
        {
            "post_id": "seed_2",
            "user_id": "seed_u2",
            "author_name": "Savita Nani",
            "city": "Jaipur",
            "family_code": "PUBLIC",
            "dish": "Gajar Halwa",
            "tip": "Gajar ko pehle 2 chammach desi ghee me 5 min bhuno, phir malai wala doodh daalo.",
            "visibility": "Public",
            "likes": 38,
            "liked_by": [],
            "ratings": [5, 5, 4],
            "comments": [],
            "created_at": "18 Dec 2026",
        },
    ]


def load_community_posts():
    """community_data.json se saare posts load karega."""
    if not os.path.exists(COMMUNITY_FILE):
        posts = _starter_posts()
        save_community_posts(posts)
        return posts
    try:
        with open(COMMUNITY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
    except Exception:
        pass
    return _starter_posts()


def save_community_posts(posts):
    """Saare posts ko community_data.json me permanently save karega."""
    with open(COMMUNITY_FILE, "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False, indent=2)


def add_community_post(user, dadi_name, dish, tip, visibility="Public"):
    """Naya post user_id aur family_code ke saath community_data.json me add karega."""
    posts = load_community_posts()
    new_post = {
        "post_id": f"post_{uuid.uuid4().hex[:8]}",
        "user_id": user["user_id"],
        "author_name": dadi_name.strip(),
        "city": user.get("city", "India"),
        "family_code": user.get("family_code", "PUBLIC"),
        "dish": dish.strip() or "Home Special",
        "tip": tip.strip(),
        "visibility": visibility,
        "likes": 1,
        "liked_by": [user["user_id"]],
        "ratings": [5],
        "comments": [],
        "created_at": datetime.datetime.now().strftime("%d %b %Y, %I:%M %p"),
    }
    posts.insert(0, new_post)
    save_community_posts(posts)
    return new_post


def _avg_rating(ratings):
    return round(sum(ratings) / len(ratings), 1) if ratings else 0.0


def get_user_community_stats(user_id):
    """Profile card ke liye user ki Total Recipes aur Avg Rating calculate karega."""
    posts = load_community_posts()
    my_posts = [p for p in posts if p.get("user_id") == user_id]
    all_ratings = [r for p in my_posts for r in p.get("ratings", [])]
    return len(my_posts), _avg_rating(all_ratings)


def _get_dadi_of_the_week(visible_posts):
    """Highest likes + avg rating ke basis par Dadi of the Week chunega."""
    if not visible_posts:
        return None
    return max(
        visible_posts,
        key=lambda p: p.get("likes", 0) + (_avg_rating(p.get("ratings", [])) * 10),
    )


# ==========================================
# 3. MAIN COMMUNITY FEED UI (3 LANGUAGES)
# ==========================================
def render_community_tab(user, current_dish="Home Recipe", language="Hinglish"):
    """
    Real Community UI:
    - Share Form (validation + flash success message + JSON save)
    - Dadi of the Week Card
    - Public / Private (same family_code only) Feed
    - Like Toggle + 5-Star Rating + Comments
    """
    lbl = COMM_LABELS.get(language, COMM_LABELS["Hinglish"])
    user_id = user["user_id"]
    fam_code = user["family_code"]

    if "comm_form_id" not in st.session_state:
        st.session_state["comm_form_id"] = 0

    st.markdown(
        f"""
        <div style="
            background-color: #FFF8F0;
            border-left: 6px solid #8B4513;
            padding: 12px 18px;
            border-radius: 10px;
            margin-bottom: 14px;
        ">
            <h2 style="margin: 0; color: #8B4513;">{lbl['header']}</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Agar abhi-abhi share hua ho to green success banner dikhao
    if st.session_state.get("comm_flash_msg"):
        st.success(st.session_state.pop("comm_flash_msg"))

    # --- 1. SHARE FORM (Sabse upar taaki click karte hi turant dikhe) ---
    with st.container(border=True):
        st.subheader(lbl["share_title"])
        form_id = st.session_state["comm_form_id"]

        with st.form(f"community_share_form_{form_id}"):
            sc1, sc2 = st.columns(2)
            with sc1:
                dadi_name = st.text_input(
                    lbl["dadi_lbl"],
                    value=user.get("name", ""),
                    placeholder=lbl["dadi_ph"],
                )
            with sc2:
                dish_in = st.text_input(lbl["dish_lbl"], value=current_dish)

            tip_in = st.text_area(lbl["tip_lbl"], placeholder=lbl["tip_ph"], height=90)

            vis_choice = st.radio(
                lbl["vis_lbl"],
                [lbl["vis_public"], lbl["vis_private"]],
                horizontal=True,
            )

            share_submitted = st.form_submit_button(
                lbl["share_btn"], type="primary", use_container_width=True
            )

            if share_submitted:
                if not dadi_name.strip() or not tip_in.strip():
                    st.error(lbl["err_empty"])
                else:
                    vis_value = "Private" if vis_choice == lbl["vis_private"] else "Public"
                    add_community_post(
                        user=user,
                        dadi_name=dadi_name,
                        dish=dish_in,
                        tip=tip_in,
                        visibility=vis_value,
                    )
                    st.session_state["comm_form_id"] += 1
                    st.session_state["comm_flash_msg"] = lbl["share_success"]
                    st.rerun()

    # --- 2. PRIVACY-SAFE POST FILTERING ---
    all_posts = load_community_posts()
    # Private posts SIRF same family_code wale members ko dikhenge
    visible_posts = [
        p for p in all_posts
        if p.get("visibility", "Public") == "Public" or p.get("family_code") == fam_code
    ]

    # --- 3. DADI OF THE WEEK ---
    top_dadi = _get_dadi_of_the_week(visible_posts)
    if top_dadi:
        top_avg = _avg_rating(top_dadi.get("ratings", []))
        st.markdown(
            f"""
            <div style="
                background: linear-gradient(90deg, #FFF3E0, #FFE0B2);
                border: 2px solid #8B4513;
                border-radius: 12px;
                padding: 14px 18px;
                margin: 12px 0;
                color: #3E2723;
            ">
                <div style="font-weight:700; color:#8B4513; font-size:1.05rem;">{lbl['dadi_week_title']}</div>
                <div style="font-size:1.15rem; font-weight:700; margin-top:4px;">
                    👑 {top_dadi['author_name']} ({top_dadi.get('city', 'India')}) — 🍲 {top_dadi['dish']}
                </div>
                <div style="margin-top:4px;">❤️ {top_dadi.get('likes', 0)} Likes  |  ⭐ {top_avg}/5  |  💬 <em>"{top_dadi['tip']}"</em></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # --- 4. FEED FILTER ---
    feed_filter = st.radio(
        lbl["filter_lbl"],
        [lbl["f_all"], lbl["f_family"], lbl["f_public"]],
        horizontal=True,
        key="comm_feed_filter",
    )

    if feed_filter == lbl["f_family"]:
        filtered_posts = [p for p in visible_posts if p.get("family_code") == fam_code]
    elif feed_filter == lbl["f_public"]:
        filtered_posts = [p for p in visible_posts if p.get("visibility", "Public") == "Public"]
    else:
        filtered_posts = visible_posts

    if not filtered_posts:
        st.info(lbl["no_posts"])
        return

    # --- 5. POSTS LIST (LIKE + 5-STAR RATING + COMMENTS) ---
    for post in filtered_posts:
        pid = post["post_id"]
        avg_r = _avg_rating(post.get("ratings", []))
        vis_badge = lbl["badge_private"] if post.get("visibility") == "Private" else lbl["badge_public"]

        with st.container(border=True):
            h_left, h_right = st.columns([4, 1.2])
            with h_left:
                st.subheader(f"🍲 {post['dish']} — {post['author_name']} ({post.get('city', 'India')})")
                st.caption(f"{vis_badge}  |  ⭐ **{avg_r}/5** ({len(post.get('ratings', []))})  |  🕒 {post.get('created_at', '')}")
                st.write(f'💬 *"{post["tip"]}"*')

            with h_right:
                liked_by = post.get("liked_by", [])
                already_liked = user_id in liked_by
                heart = "❤️" if already_liked else "🤍"
                if st.button(f"{heart} {post.get('likes', 0)}", key=f"like_{pid}", use_container_width=True):
                    for p in all_posts:
                        if p["post_id"] == pid:
                            lb = p.setdefault("liked_by", [])
                            if user_id in lb:
                                lb.remove(user_id)
                                p["likes"] = max(0, p.get("likes", 1) - 1)
                            else:
                                lb.append(user_id)
                                p["likes"] = p.get("likes", 0) + 1
                            break
                    save_community_posts(all_posts)
                    st.rerun()

            # 5-Star Rating Row
            rc1, rc2, _ = st.columns([1.4, 1, 2.5])
            with rc1:
                star_val = st.selectbox(
                    lbl["rate_lbl"],
                    [5, 4, 3, 2, 1],
                    format_func=lambda x: "⭐" * x,
                    key=f"star_sel_{pid}",
                    label_visibility="collapsed",
                )
            with rc2:
                if st.button(lbl["rate_btn"], key=f"rate_btn_{pid}", use_container_width=True):
                    for p in all_posts:
                        if p["post_id"] == pid:
                            p.setdefault("ratings", []).append(int(star_val))
                            break
                    save_community_posts(all_posts)
                    st.session_state["comm_flash_msg"] = lbl["rated_msg"]
                    st.rerun()

            # Comments Expander
            comments = post.get("comments", [])
            with st.expander(f"{lbl['comments_lbl']} ({len(comments)})", expanded=False):
                for cm in comments:
                    st.write(f"• **{cm['by']}:** {cm['text']}")

                with st.form(f"cm_form_{pid}", clear_on_submit=True):
                    cc1, cc2 = st.columns([4, 1])
                    with cc1:
                        cm_text = st.text_input(
                            "Comment",
                            placeholder=lbl["comment_ph"],
                            label_visibility="collapsed",
                        )
                    with cc2:
                        cm_sub = st.form_submit_button(lbl["comment_btn"], use_container_width=True)
                    if cm_sub and cm_text.strip():
                        for p in all_posts:
                            if p["post_id"] == pid:
                                p.setdefault("comments", []).append({
                                    "by": f"{user['name']} ({user.get('city', 'India')})",
                                    "text": cm_text.strip(),
                                })
                                break
                        save_community_posts(all_posts)
                        st.rerun()