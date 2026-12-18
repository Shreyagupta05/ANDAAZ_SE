import re
import streamlit as st
from utils.dynamic_engine import match_ingredient_info


def _extract_grams_number(grams_text):
    """'150 g' ya '250 ml' se number nikalo."""
    m = re.search(r"(\d+(?:\.\d+)?)", str(grams_text or ""))
    return float(m.group(1)) if m else 50.0


def _get_hostel_hack(dish_name, language="Hinglish"):
    """Dish ke hisaab se 3 languages me smart hostel hack do."""
    d = (dish_name or "").lower()
    hacks = {
        "upma": {
            "English": "Dry roast suji in bulk on Sunday and store in a jar — weekday hostel Upma gets ready in 6 minutes in an electric kettle!",
            "Hindi": "रविवार को थोड़ी ज़्यादा सूजी भूनकर डिब्बे में रख लो — पूरे हफ्ते हॉस्टल केतली में उपमा सिर्फ 6 मिनट में तैयार होगा!",
            "Hinglish": "Sunday ko thodi zyada suji bhun kar dabbe me rakh lo — poore hafte hostel kettle me Upma sirf 6 minute me ban jayega!",
        },
        "poha": {
            "English": "Rinse poha in a strainer for 15 seconds only (never soak it!) so it stays fluffy even in a hostel kettle.",
            "Hindi": "पोहे को छलनी में सिर्फ 15 सेकंड धोएं (भिगोएं नहीं!) ताकि हॉस्टल केतली में भी खिला-खिला बने।",
            "Hinglish": "Pohe ko chhalni me sirf 15 second dho lo (bhigona mat!) taaki hostel kettle me bhi ekdum khila-khila bane.",
        },
        "halwa": {
            "English": "Skip slow milk reduction — add 2 spoons of milk powder at the end for instant rich khoya taste in half the time!",
            "Hindi": "दूध घंटों उबालने के बजाय अंत में 2 चम्मच मिल्क पाउडर डाल दो — आधे समय में असली खोये जैसा स्वाद आएगा!",
            "Hinglish": "Doodh ghanto kadhane ke bajay last me 2 chammach milk powder daal do — aadhe time me asli khoye jaisa swaad aayega!",
        },
        "rajma": {
            "English": "Soak rajma overnight in a thermos with warm water; next day it boils soft in half the time and saves electricity/gas!",
            "Hindi": "रात में थर्मस के गुनगुने पानी में राजमा भिगो दो; अगले दिन आधे समय में नरम उबल जाएगा!",
            "Hinglish": "Raat ko thermos ke gungune paani me rajma bhigo do; agle din aadhe time me soft ubal jayega!",
        },
    }

    for key, texts in hacks.items():
        if key in d:
            return texts.get(language, texts["Hinglish"])

    default_hack = {
        "English": f"Hostel Hack for {dish_name}: Buy small sachets of spices/oil from the local kirana store and pre-chop veggies together to save both money and time!",
        "Hindi": f"{dish_name} के लिए हॉस्टल हैक: मसाले और तेल के छोटे पाउच लोकल किराना से लें और सब्ज़ियाँ एक साथ काटकर रखें — समय और पैसे दोनों बचेंगे!",
        "Hinglish": f"{dish_name} ke liye Hostel Hack: Masale aur oil ke chhote pouches local kirana se lo aur veggies pehle se kaat kar rakho — time aur paise dono bachenge!",
    }
    return default_hack.get(language, default_hack["Hinglish"])


def get_grocery_plan(dish, language="Hinglish", conversions=None):
    """Live recipe conversions se dynamic grocery items aur approx student budget banayega."""
    items = []
    seen_ids = set()

    if conversions:
        for row in conversions:
            andaaz_txt = row.get("andaaz", "")
            grams_txt = row.get("grams", "50 g")
            ing = match_ingredient_info(andaaz_txt)

            if ing:
                if ing.get("skip_grocery"):
                    continue
                if ing["id"] in seen_ids:
                    continue
                seen_ids.add(ing["id"])

                grams_num = _extract_grams_number(grams_txt)
                est_price = max(ing["min_price"], round((grams_num / 100.0) * ing["price_per_100"]))
                items.append({
                    "Item": ing["names"].get(language, ing["names"]["Hinglish"]),
                    "Quantity": grams_txt,
                    "Price": int(est_price),
                    "Store": ing["store"].get(language, ing["store"]["Hinglish"]),
                    "pantry_basic": ing.get("pantry_basic", False),
                })
            else:
                clean_name = andaaz_txt.strip().title()
                if not clean_name or any(w in clean_name.lower() for w in ["water", "pani", "paani", "पानी"]):
                    continue
                grams_num = _extract_grams_number(grams_txt)
                est_price = max(10, round((grams_num / 100.0) * 15))
                items.append({
                    "Item": clean_name,
                    "Quantity": grams_txt,
                    "Price": int(est_price),
                    "Store": "Blinkit / Kirana",
                    "pantry_basic": False,
                })

    if not items:
        items = [
            {"Item": f"{dish} Main Ingredient", "Quantity": "200 g", "Price": 35, "Store": "Blinkit / Zepto", "pantry_basic": False},
            {"Item": "Onion & Tomato", "Quantity": "200 g", "Price": 20, "Store": "Blinkit / Sabzi Mandi", "pantry_basic": False},
            {"Item": "Cooking Oil", "Quantity": "50 ml", "Price": 12, "Store": "Local Kirana", "pantry_basic": True},
            {"Item": "Basic Spices (Haldi, Jeera, Salt)", "Quantity": "20 g", "Price": 15, "Store": "Local Kirana", "pantry_basic": True},
        ]

    total_budget = sum(int(x["Price"]) for x in items)
    copy_lines = [f"- {x['Item']} ({x['Quantity']}) - Rs {x['Price']}" for x in items]
    copy_lines.append(f"Estimated Total: Rs {total_budget}")

    return {
        "items": items,
        "total_budget": total_budget,
        "hack": _get_hostel_hack(dish, language=language),
        "copy_text": "\n".join(copy_lines),
    }


def render_dynamic_grocery_tab(current_dish, current_mode, language, servings, conversions):
    """Tab 3: Poora interactive, 3-language, live-updating Hostel Grocery module."""
    labels = {
        "Hinglish": {
            "header": "🛒 Hostel Mode: Smart Dynamic Grocery",
            "subtitle": "Live recipe + servings ke hisaab se auto-updated list! Jo saman pehle se hai use uncheck karo.",
            "scaler_note": "🍽️ **Live Synced:** {s} servings aur tumhari latest recipe ke hisaab se quantities aur prices updated hain!",
            "ghar_note": "💡 Aap abhi **Ghar Mode** me ho, phir bhi humne aapki live recipe ka Hostel Grocery plan ready rakha hai!",
            "pantry_btn": "🧂 Basic Masale/Oil Pehle Se Hain (Uncheck Basics)",
            "select_all_btn": "✅ Sab Items Select Karo",
            "list_title": "📋 Apni Shopping List Customize Karo (Tick = Kharidna Hai):",
            "add_expander": "➕ Koi Extra Item Add Karo (jaise Dahi, Sev, Bread)",
            "add_name": "Item ka Naam",
            "add_name_ph": "e.g. Ratlami Sev / Dahi",
            "add_qty": "Quantity",
            "add_qty_ph": "e.g. 100 g / 1 pack",
            "add_price": "Approx Price (Rs)",
            "add_btn": "➕ List me Jodo",
            "clear_custom_btn": "🗑️ Extra Items Hatao",
            "m_buy": "🛍️ Kharidne Wale Items",
            "m_saved": "💚 Pantry se Bachat",
            "m_bill": "💰 Final Estimated Bill",
            "budget_prefix": "Is recipe ka final kharcha (sirf checked items): Rs",
            "hack_title": "💡 Hostel Hack Box",
            "blinkit_title": "⚡ Instant Blinkit / Zepto Shopping List (Auto-Updated):",
            "blinkit_info": "Neeche right-side copy icon par click karke Blinkit/Zepto app me paste karo!",
            "all_in_pantry": "🎉 Waah! Saara saman hostel me pehle se hai — Rs 0 kharcha!",
            "approx_note": "*Prices approx Indian quick-commerce / kirana estimates hain.",
        },
        "Hindi": {
            "header": "🛒 हॉस्टल मोड: स्मार्ट डायनामिक ग्रोसरी",
            "subtitle": "लाइव रेसिपी और सर्विंग्स के हिसाब से ऑटो-अपडेटेड लिस्ट! जो सामान पहले से है उसे अनचेक करें।",
            "scaler_note": "🍽️ **लाइव सिंक:** {s} लोगों और आपकी लेटेस्ट रेसिपी के हिसाब से मात्रा और बजट अपडेट है!",
            "ghar_note": "💡 आप अभी **Ghar Mode** में हैं, फिर भी हमने आपकी लाइव रेसिपी का हॉस्टल ग्रोसरी बजट तैयार रखा है!",
            "pantry_btn": "🧂 बेसिक मसाले/तेल पहले से हैं (अनचेक करें)",
            "select_all_btn": "✅ सभी आइटम चुनें",
            "list_title": "📋 अपनी शॉपिंग लिस्ट कस्टमाइज़ करें (टिक = खरीदना है):",
            "add_expander": "➕ कोई एक्स्ट्रा सामान जोड़ें (जैसे दही, सेव, ब्रेड)",
            "add_name": "सामान का नाम",
            "add_name_ph": "जैसे: रतलामी सेव / दही",
            "add_qty": "मात्रा",
            "add_qty_ph": "जैसे: 100 g / 1 पैकेट",
            "add_price": "अनुमानित कीमत (Rs)",
            "add_btn": "➕ लिस्ट में जोड़ें",
            "clear_custom_btn": "🗑️ एक्स्ट्रा सामान हटाएं",
            "m_buy": "🛍️ खरीदने वाले आइटम",
            "m_saved": "💚 किचन से बचत",
            "m_bill": "💰 फाइनल अनुमानित बिल",
            "budget_prefix": "इस रेसिपी का कुल खर्च (सिर्फ चुने गए आइटम): Rs",
            "hack_title": "💡 हॉस्टल हैक बॉक्स",
            "blinkit_title": "⚡ तुरंत Blinkit / Zepto शॉपिंग लिस्ट (ऑटो-अपडेटेड):",
            "blinkit_info": "नीचे कॉपी आइकन पर क्लिक करें और Blinkit/Zepto ऐप में पेस्ट करें!",
            "all_in_pantry": "🎉 बढ़िया! सारा सामान पहले से है — कुल खर्च Rs 0!",
            "approx_note": "*कीमतें अनुमानित भारतीय किराना / क्विक-कॉमर्स रेट पर आधारित हैं।",
        },
        "English": {
            "header": "🛒 Hostel Mode: Smart Dynamic Grocery",
            "subtitle": "Auto-synced with your live recipe & servings! Uncheck items you already have in your room.",
            "scaler_note": "🍽️ **Live Synced:** Quantities & estimated costs auto-updated for {s} servings of your current recipe!",
            "ghar_note": "💡 You are currently in **Ghar Mode**, and we still built a live Hostel Grocery plan for this recipe!",
            "pantry_btn": "🧂 Already Have Basics (Uncheck Salt/Oil/Spices)",
            "select_all_btn": "✅ Select All Items",
            "list_title": "📋 Customize Your Shopping List (Checked = To Buy):",
            "add_expander": "➕ Add an Extra Item (e.g. Curd, Sev, Bread)",
            "add_name": "Item Name",
            "add_name_ph": "e.g. Ratlami Sev / Curd",
            "add_qty": "Quantity",
            "add_qty_ph": "e.g. 100 g / 1 pack",
            "add_price": "Approx Price (Rs)",
            "add_btn": "➕ Add to List",
            "clear_custom_btn": "🗑️ Clear Extra Items",
            "m_buy": "🛍️ Items to Buy",
            "m_saved": "💚 Pantry Savings",
            "m_bill": "💰 Final Estimated Bill",
            "budget_prefix": "Final estimated cost (checked items only): Rs",
            "hack_title": "💡 Hostel Hack Box",
            "blinkit_title": "⚡ Instant Blinkit / Zepto Shopping List (Auto-Updated):",
            "blinkit_info": "Click the copy button on the top-right of the box below and paste into Blinkit/Zepto!",
            "all_in_pantry": "🎉 Awesome! You already have everything in stock — Rs 0 spend!",
            "approx_note": "*Prices are approximate Indian quick-commerce / kirana estimates.",
        },
    }
    t6 = labels.get(language, labels["Hinglish"])

    if "custom_grocery_items" not in st.session_state:
        st.session_state["custom_grocery_items"] = []

    plan = get_grocery_plan(current_dish, language=language, conversions=conversions)
    base_items = plan["items"]
    all_items = base_items + st.session_state["custom_grocery_items"]

    dish_slug = re.sub(r"[^a-z0-9]+", "_", current_dish.lower()).strip("_") or "dish"

    st.markdown(
        f"""
        <div style="
            background-color: #FFF8F0;
            border-left: 6px solid #8B4513;
            padding: 12px 18px;
            border-radius: 10px;
            margin-bottom: 12px;
        ">
            <h2 style="margin: 0; color: #8B4513;">{t6['header']} — {current_dish}</h2>
            <p style="margin: 4px 0 0 0; color: #5D4037; font-size: 0.95rem;">{t6['subtitle']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption(t6["scaler_note"].format(s=servings))
    if current_mode != "Hostel Mode":
        st.info(t6["ghar_note"])

    qcol1, qcol2 = st.columns(2)
    with qcol1:
        if st.button(t6["pantry_btn"], use_container_width=True, key=f"uncheck_basics_{dish_slug}"):
            for idx, item in enumerate(all_items):
                if item.get("pantry_basic"):
                    st.session_state[f"gchk_{dish_slug}_{idx}"] = False
            st.rerun()
    with qcol2:
        if st.button(t6["select_all_btn"], use_container_width=True, key=f"select_all_{dish_slug}"):
            for idx in range(len(all_items)):
                st.session_state[f"gchk_{dish_slug}_{idx}"] = True
            st.rerun()

    st.write("")
    st.markdown(f"**{t6['list_title']}**")

    checked_items = []
    saved_amount = 0

    with st.container(border=True):
        for idx, item in enumerate(all_items):
            chk_key = f"gchk_{dish_slug}_{idx}"
            if chk_key not in st.session_state:
                st.session_state[chk_key] = True

            c1, c2, c3, c4 = st.columns([2.5, 1.2, 1.0, 1.5])
            with c1:
                is_checked = st.checkbox(item["Item"], key=chk_key)
            with c2:
                st.markdown(f"`{item['Quantity']}`")
            with c3:
                st.markdown(f"**Rs {item['Price']}**")
            with c4:
                st.caption(item["Store"])

            if is_checked:
                checked_items.append(item)
            else:
                saved_amount += int(item["Price"])

    with st.expander(t6["add_expander"], expanded=False):
        with st.form("grocery_add_item_form", clear_on_submit=True):
            ac1, ac2, ac3 = st.columns([2, 1.2, 1])
            with ac1:
                new_name = st.text_input(t6["add_name"], placeholder=t6["add_name_ph"])
            with ac2:
                new_qty = st.text_input(t6["add_qty"], placeholder=t6["add_qty_ph"])
            with ac3:
                new_price = st.number_input(t6["add_price"], min_value=1, max_value=2000, value=20, step=5)

            add_sub = st.form_submit_button(t6["add_btn"], type="primary")
            if add_sub and new_name.strip():
                st.session_state["custom_grocery_items"].append({
                    "Item": new_name.strip(),
                    "Quantity": new_qty.strip() or "1 pack",
                    "Price": int(new_price),
                    "Store": "Blinkit / Kirana",
                    "pantry_basic": False,
                })
                st.rerun()

        if st.session_state["custom_grocery_items"]:
            if st.button(t6["clear_custom_btn"], key="btn_clear_custom_grocery"):
                st.session_state["custom_grocery_items"] = []
                st.rerun()

    final_bill = sum(int(x["Price"]) for x in checked_items)
    st.write("")
    mc1, mc2, mc3 = st.columns(3)
    with mc1:
        st.metric(t6["m_buy"], f"{len(checked_items)} / {len(all_items)}")
    with mc2:
        st.metric(t6["m_saved"], f"Rs {saved_amount}")
    with mc3:
        st.metric(t6["m_bill"], f"Rs {final_bill}")

    st.markdown(
        f"""
        <div style="
            background-color: #8B4513;
            color: #FFF8F0;
            padding: 14px 20px;
            border-radius: 10px;
            font-size: 1.12rem;
            font-weight: 700;
            margin: 10px 0 14px 0;
        ">
            💰 {t6['budget_prefix']} {final_bill}
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div style="
            background-color: #FFF3E0;
            border-left: 6px solid #E65100;
            padding: 14px 18px;
            border-radius: 10px;
            color: #4E342E;
            margin-bottom: 14px;
        ">
            <strong>{t6['hack_title']}</strong><br>
            {plan['hack']}
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader(t6["blinkit_title"])
    if not checked_items:
        st.success(t6["all_in_pantry"])
    else:
        st.caption(t6["blinkit_info"])
        copy_lines = [f"🍲 ANDAAZ SE — {current_dish} ({servings} servings)"]
        copy_lines.extend(
            f"- {x['Item']} ({x['Quantity']}) ~ Rs {x['Price']}" for x in checked_items
        )
        copy_lines.append(f"Estimated Total: Rs {final_bill}")
        st.code("\n".join(copy_lines), language="text")

    st.caption(t6["approx_note"])