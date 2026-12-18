import re


# ==========================================
# 1. 3-LANGUAGE CHATBOT UI TEXT & QUICK BUTTONS
# ==========================================
DADI_UI = {
    "English": {
        "header": "👵 Ask Dadi — Smart Kitchen & Hostel Helper",
        "subtitle": "Ask about substitutions (cooker, ghee, sugar, induction, mixer) or live calories, time & steps!",
        "quick_label": "⚡ Quick Questions for Dadi:",
        "quick_questions": [
            "No kadhai, can I use cooker?",
            "No ghee, what to use?",
            "How to make it low sugar?",
            "No gas, can I cook on induction?",
            "How many calories & time?",
            "Tell me the cooking steps",
        ],
        "input_label": "💬 Ask Dadi anything (English / Hindi / Hinglish):",
        "input_ph": "e.g. kadhai nahi hai, cooker me banau? ya calories kitni hai?",
        "ask_btn": "👵 Ask Dadi",
        "you_prefix": "🙋 You:",
        "dadi_prefix": "👵 Dadi:",
        "clear_btn": "🗑️ Clear Chat",
    },
    "Hindi": {
        "header": "👵 दादी से पूछें — स्मार्ट किचन और हॉस्टल हेल्पर",
        "subtitle": "कड़ाही, घी, चीनी, इंडक्शन, मिक्सी के विकल्प या अपनी डिश की कैलोरी, समय और स्टेप्स पूछें!",
        "quick_label": "⚡ दादी से झटपट सवाल पूछें:",
        "quick_questions": [
            "कड़ाही नहीं है, कुकर में बनाऊं?",
            "घी नहीं है, क्या डालूं?",
            "चीनी कम या गुड़ में कैसे बनाएं?",
            "गैस नहीं है, इंडक्शन पर बनेगा?",
            "कैलोरी और समय कितना लगेगा?",
            "बनाने के स्टेप्स बताओ",
        ],
        "input_label": "💬 दादी से कुछ भी पूछें (हिंदी / Hinglish / English):",
        "input_ph": "जैसे: कड़ाही नहीं है कुकर में बनाऊं? या कैलोरी कितनी है?",
        "ask_btn": "👵 दादी से पूछें",
        "you_prefix": "🙋 आप:",
        "dadi_prefix": "👵 दादी:",
        "clear_btn": "🗑️ चैट साफ करें",
    },
    "Hinglish": {
        "header": "👵 Ask Dadi — Smart Kitchen & Hostel Helper",
        "subtitle": "Kadhai, ghee, cheeni, induction, mixer ka jugad ya current dish ki calories, time & steps pucho!",
        "quick_label": "⚡ Dadi se Jhatpat Pucho:",
        "quick_questions": [
            "Kadhai nahi hai, cooker me banau?",
            "Ghee nahi hai, oil/butter chalega?",
            "Cheeni kam ya gud me kaise banau?",
            "Gas nahi hai, induction pe banega?",
            "Calories aur time kitna lagega?",
            "Recipe ke steps batao",
        ],
        "input_label": "💬 Dadi se kuch bhi pucho (Hinglish / Hindi / English):",
        "input_ph": "e.g. bina kadhai ke kaise banau? ya mixer nahi hai kya karu?",
        "ask_btn": "👵 Dadi se Pucho",
        "you_prefix": "🙋 Aap:",
        "dadi_prefix": "👵 Dadi:",
        "clear_btn": "🗑️ Clear Chat",
    },
}


# ==========================================
# 2. INTENT KEYWORD GROUPS (HINGLISH + HINDI + ENGLISH)
# ==========================================
INTENT_GROUPS = {
    "kadhai_cooker": [
        "kadhai", "kadai", "kadhai nahi", "cooker", "cooker me", "pressure cooker",
        "bina kadhai", "kadhai ke bina", "no kadhai", "pan me", "patila", "bhagona",
        "कड़ाही", "कढ़ाई", "कुकर", "बिना कड़ाही", "प्रेशर कुकर",
    ],
    "ghee_sub": [
        "ghee", "ghee nahi", "ghee ke bina", "bina ghee", "no ghee", "butter",
        "makkhan", "oil se", "tel se", "refined", "without ghee",
        "घी", "घी नहीं", "मक्खन", "तेल से", "बिना घी",
    ],
    "cheeni_sub": [
        "cheeni", "chini", "cheeni kam", "sugar", "sugar kam", "low sugar", "no sugar",
        "diabetes", "diabetic", "gud", "gur", "jaggery", "meetha kam", "shakkar",
        "चीनी", "चीनी कम", "शक्कर", "गुड़", "शुगर", "डायबिटीज", "मीठा कम",
    ],
    "gas_induction": [
        "gas", "gas nahi", "no gas", "induction", "induction pe", "induction par",
        "kettle", "electric kettle", "hostel", "heater", "microwave", "bina gas",
        "गैस", "गैस नहीं", "इंडक्शन", "केतली", "हॉस्टल", "माइक्रोवेव",
    ],
    "mixer_sub": [
        "mixer", "mixie", "mixi", "grinder", "bina mixer", "no mixer", "mixer nahi",
        "peesna", "paste", "blend", "grate", "kaddukas",
        "मिक्सर", "मिक्सी", "ग्राइंडर", "बिना मिक्सी", "पीसना",
    ],
    "milk_khoya": [
        "khoya", "mawa", "mava", "khoya nahi", "no khoya", "bina khoya",
        "doodh nahi", "no milk", "milk powder", "malai",
        "खोया", "मावा", "खोया नहीं", "बिना खोया", "मिल्क पाउडर",
    ],
    "calories_info": [
        "calorie", "calories", "kcal", "calories kitni", "kitni calorie",
        "protein", "nutrition", "healthy", "weight", "diet", "fat",
        "कैलोरी", "कैलोरी कितनी", "प्रोटीन", "पोषण", "हेल्दी",
    ],
    "time_info": [
        "time", "kitna time", "time lagega", "kitni der", "minutes", "mins",
        "how long", "cook time", "jaldi", "samay",
        "समय", "टाइम", "कितना समय", "कितनी देर",
    ],
    "steps_info": [
        "step", "steps", "steps batao", "kaise banaye", "kaise banau", "kaise banaen",
        "tarika", "vidhi", "method", "process", "how to make", "how to cook",
        "स्टेप", "स्टेप्स", "कैसे बनाएं", "कैसे बनाऊं", "विधि", "तरीका",
    ],
    "ingredients_info": [
        "ingredient", "ingredients", "samagri", "saman", "kya kya lagega",
        "kitna gram", "grams", "quantity", "list batao",
        "सामग्री", "सामान", "क्या क्या लगेगा", "ग्राम",
    ],
}


def get_dadi_ui(language="Hinglish"):
    """Selected language ke hisaab se chatbot UI labels return karega."""
    return DADI_UI.get(language, DADI_UI["Hinglish"])


def _detect_intent(question):
    """Exact match ke bajay keyword-group scoring se user ka asli intent pehchanega."""
    q = re.sub(r"[?!.,।]+", " ", str(question or "").lower()).strip()
    if not q:
        return "general"

    best_intent = "general"
    best_score = 0

    for intent_name, keywords in INTENT_GROUPS.items():
        score = 0
        for kw in keywords:
            if kw in q:
                # Multi-word phrases (jaise 'kadhai nahi', 'cheeni kam') ko zyada weight do
                score += 2 if " " in kw else 1
        if score > best_score:
            best_score = score
            best_intent = intent_name

    return best_intent


def get_dadi_reply(question, dish="Home Recipe", language="Hinglish", recipe_data=None, servings=1):
    """
    Intent-based Dadi Chatbot (3 Languages):
    - Substitutions: kadhai/cooker, ghee/oil, cheeni/gud, gas/induction, mixer, khoya
    - Live Dish Data: calories, cook_time, numbered steps, exact grams
    """
    lang = language if language in ("English", "Hindi", "Hinglish") else "Hinglish"
    intent = _detect_intent(question)
    rdata = recipe_data or {}

    active_dish = rdata.get("detected_dish") or dish or "Home Recipe"
    total_cal = rdata.get("total_calories", 0)
    protein = rdata.get("protein", "—")
    cook_time = rdata.get("cook_time", "20 mins")
    conversions = rdata.get("conversions", [])
    steps_list = (rdata.get("steps_3lang") or {}).get(lang, [])

    # --- 1. DYNAMIC LIVE DISH INTENTS (CALORIES, TIME, STEPS, INGREDIENTS) ---
    if intent == "calories_info":
        per_serv = round(total_cal / max(1, int(servings))) if total_cal else 0
        if lang == "English":
            return (
                f"Beta, {active_dish} ({servings} serving) has approx **{total_cal} kcal** (~{per_serv} kcal/serving) and **{protein} protein**.\n"
                f"💡 Dadi's Hack: Use 1 tsp less ghee/oil and swap extra sugar with jaggery or dates to keep it lighter!"
            )
        if lang == "Hindi":
            return (
                f"बेटा, तुम्हारी {active_dish} ({servings} सर्विंग) में लगभग **{total_cal} कैलोरी** (~{per_serv} प्रति सर्विंग) और **{protein} प्रोटीन** है।\n"
                f"💡 दादी का नुस्खा: 1 चम्मच घी/तेल कम रखो और ज़्यादा मिठास के लिए गुड़ या खजूर डालो, स्वाद भी रहेगा और हल्का भी!"
            )
        return (
            f"Beta, tumhari {active_dish} ({servings} serving) me approx **{total_cal} kcal** (~{per_serv} kcal/serving) aur **{protein} protein** hai.\n"
            f"💡 Dadi ka Hack: 1 chammach ghee/oil kam rakho aur sugar ki jagah thoda gud daalo — swaad wahi, calories kam!"
        )

    if intent == "time_info":
        if lang == "English":
            return (
                f"Beta, {active_dish} usually takes around **{cook_time}** on medium-low flame.\n"
                f"💡 Dadi's Hack: Use warm water/milk and cover the lid for the first 5 minutes to cut cooking time almost in half!"
            )
        if lang == "Hindi":
            return (
                f"बेटा, {active_dish} बनने में धीमी-मध्यम आंच पर लगभग **{cook_time}** लगेंगे।\n"
                f"💡 दादी का नुस्खा: गुनगुना पानी/दूध इस्तेमाल करो और शुरू के 5 मिनट ढक्कन ढक कर पकाओ, समय आधा बचेगा!"
            )
        return (
            f"Beta, {active_dish} banne me medium-low aanch par lagbhag **{cook_time}** lagenge.\n"
            f"💡 Dadi ka Hack: Gunguna paani/doodh use karo aur shuru ke 5 minute dhak kar pakao, aadhe time me taiyaar ho jayega!"
        )

    if intent == "steps_info":
        if steps_list:
            short_steps = " → ".join(f"{i}. {s}" for i, s in enumerate(steps_list[:4], start=1))
        else:
            short_steps = {
                "English": f"1. Prep ingredients for {active_dish} → 2. Sauté base on low flame → 3. Add spices/liquid & simmer till done.",
                "Hindi": f"1. {active_dish} की सामग्री काटकर तैयार करो → 2. धीमी आंच पर हल्का भूनो → 3. मसाले/दूध डालकर पकने तक चलाओ।",
                "Hinglish": f"1. {active_dish} ka saman ready karo → 2. Dheemi aanch par halka bhuno → 3. Masale/liquid daal kar pakne tak chalao.",
            }[lang]

        if lang == "English":
            return (
                f"Here are the quick steps for **{active_dish}**: {short_steps}\n"
                f"💡 Dadi's Hack: Keep the flame low while roasting so nothing sticks to the bottom!"
            )
        if lang == "Hindi":
            return (
                f"**{active_dish}** बनाने के आसान स्टेप्स: {short_steps}\n"
                f"💡 दादी का नुस्खा: भूनते समय आंच हमेशा धीमी रखो ताकि कड़ाही में नीचे चिपके नहीं!"
            )
        return (
            f"**{active_dish}** ke easy steps ye rahe beta: {short_steps}\n"
            f"💡 Dadi ka Hack: Bhunte waqt aanch dheemi rakhna taaki bartan ke neeche bilkul na lage!"
        )

    if intent == "ingredients_info":
        if conversions:
            ing_preview = ", ".join(f"{c['andaaz']} ({c['grams']})" for c in conversions[:6])
        else:
            ing_preview = "Check Tab 2 for the full exact-gram table."
        if lang == "English":
            return (
                f"For **{active_dish}** ({servings} servings), you need: {ing_preview}.\n"
                f"💡 Dadi's Hack: Keep all bowls measured on the counter before turning on the stove!"
            )
        if lang == "Hindi":
            return (
                f"**{active_dish}** ({servings} सर्विंग) के लिए सटीक सामग्री: {ing_preview}।\n"
                f"💡 दादी का नुस्खा: गैस जलाने से पहले सारी सामग्री नापकर पास रख लो, खाना कभी जलेगा नहीं!"
            )
        return (
            f"**{active_dish}** ({servings} servings) ke liye exact saman: {ing_preview}.\n"
            f"💡 Dadi ka Hack: Gas jalane se pehle saari katoriyan naap kar paas rakh lo, cooking ekdum smooth hogi!"
        )

    # --- 2. SUBSTITUTION & HOSTEL JUGAD INTENTS (2 LINES + HACK) ---
    replies = {
        "kadhai_cooker": {
            "English": (
                f"Arre beta, no kadhai? Make **{active_dish}** easily in a **pressure cooker** or heavy-bottom saucepan!\n"
                "💡 Dadi's Hack: Cook open without the whistle for sautéing, or give 1–2 low-flame whistles to soften veggies/carrots fast."
            ),
            "Hindi": (
                f"अरे बेटा, कड़ाही नहीं है तो कोई बात नहीं — **{active_dish}** प्रेशर कुकर या मोटे तले के पतीले में आराम से बन जाएगा!\n"
                "💡 दादी का नुस्खा: भूनते समय कुकर बिना सीटी के खुला रखो, और गाजर/सब्ज़ी जल्दी गलानी हो तो धीमी आंच पर 2 सीटी लगा दो।"
            ),
            "Hinglish": (
                f"Arre beta, kadhai nahi hai to tension mat lo — **{active_dish}** pressure cooker ya moti patili me mast ban jayega!\n"
                "💡 Dadi ka Hack: Bhunte waqt bina seeti ke khula chalao, aur jaldi galane ke liye low flame par 2 seeti laga do."
            ),
        },
        "ghee_sub": {
            "English": (
                f"No worries beta! Without ghee, you can make **{active_dish}** with **unsalted butter, neutral oil, or 2 tbsp fresh malai**.\n"
                "💡 Dadi's Hack: For sweets, stir in 2 spoons of fresh malai at the end — it gives the exact rich aroma of desi ghee!"
            ),
            "Hindi": (
                f"कोई बात नहीं बेटा! बिना घी के **{active_dish}** में **मक्खन, रिफाइंड तेल या 2 चम्मच ताज़ा मलाई** इस्तेमाल कर लो।\n"
                "💡 दादी का नुस्खा: मीठी डिश में आखिरी में 2 चम्मच मलाई डाल दो — बिल्कुल देसी घी जैसी खुशबू और स्वाद आ जाएगा!"
            ),
            "Hinglish": (
                f"Koi baat nahi beta! Bina ghee ke **{active_dish}** me **butter, refined oil ya 2 chammach fresh malai** daal sakte ho.\n"
                "💡 Dadi ka Hack: Halwa/meethe me aakhir me 2 chammach malai mila do — bilkul desi ghee jaisa rich swaad aayega!"
            ),
        },
        "cheeni_sub": {
            "English": (
                f"Good thinking beta! For low-sugar or diabetic-friendly **{active_dish}**, swap white sugar with **jaggery (gud), dates paste, or half the sugar**.\n"
                "💡 Dadi's Hack: Always turn OFF the flame before adding jaggery to milk dishes so the milk never curdles!"
            ),
            "Hindi": (
                f"शाबाश बेटा! कम चीनी या डायबिटीज़ के लिए **{active_dish}** में सफेद चीनी की जगह **गुड़, खजूर पेस्ट या आधी चीनी** डालो।\n"
                "💡 दादी का नुस्खा: दूध वाली डिश में गैस बंद करने के बाद ही गुड़ मिलाना, वरना दूध फट सकता है!"
            ),
            "Hinglish": (
                f"Bahut badhiya beta! Sugar kam rakhne ke liye **{active_dish}** me cheeni ki jagah **gud (jaggery) ya khajoor paste** use karo.\n"
                "💡 Dadi ka Hack: Doodh wali dish me gas band karke hi gud milana, warna doodh phat sakta hai!"
            ),
        },
        "gas_induction": {
            "English": (
                f"Hostel life hai beta, sab chalta hai! **{active_dish}** cooks great on an **induction (600–800W)** or electric kettle.\n"
                "💡 Dadi's Hack: Keep induction on low wattage and stir every 2 minutes because induction heats the center very fast!"
            ),
            "Hindi": (
                f"हॉस्टल लाइफ है बेटा, सब हो जाता है! **{active_dish}** **इंडक्शन (600–800W)** या इलेक्ट्रिक केतली में बढ़िया बनेगा।\n"
                "💡 दादी का नुस्खा: इंडक्शन का पावर कम रखो और हर 2 मिनट चलाते रहो क्योंकि इसका बीच का हिस्सा जल्दी गरम होता है!"
            ),
            "Hinglish": (
                f"Hostel life hai beta, sab jugad ho jata hai! **{active_dish}** **induction (600–800W)** ya electric kettle me aaram se ban jayega.\n"
                "💡 Dadi ka Hack: Induction ka power kam rakhna aur har 2 min chalate rehna kyunki beech me jaldi garam hota hai!"
            ),
        },
        "mixer_sub": {
            "English": (
                f"No mixer? No problem beta! Use a **grater (kaddukas), mortar-pestle, or mash with the back of a steel bowl/glass**.\n"
                "💡 Dadi's Hack: For onion-tomato gravy without a mixer, grate them finely and add a pinch of salt so they melt into a smooth paste!"
            ),
            "Hindi": (
                f"मिक्सी नहीं है तो घबराओ मत बेटा! **कद्दूकस, अदरक कूटने वाले या स्टील की कटोरी/गिलास के पीछे से** आराम से मैश कर लो।\n"
                "💡 दादी का नुस्खा: प्याज़-टमाटर को बारीक काटकर थोड़ा नमक डालकर ढक दो — बिना मिक्सी के एकदम स्मूथ ग्रेवी बन जाएगी!"
            ),
            "Hinglish": (
                f"Mixer nahi hai to ghabrao mat beta! **Kaddukas, belan, ya steel ke glass ke peeche se** aaram se mash kar lo.\n"
                "💡 Dadi ka Hack: Gravy ke liye pyaz-tamatar baarik kaat kar thoda namak daal kar dhak do — bina mixie ke paste ban jayega!"
            ),
        },
        "milk_khoya": {
            "English": (
                f"No khoya at home? Make instant khoya taste in **{active_dish}** using **2–3 spoons of milk powder or crumbled paneer**.\n"
                "💡 Dadi's Hack: Mix milk powder with 2 spoons of warm milk first so it blends smoothly without lumps!"
            ),
            "Hindi": (
                f"घर में खोया नहीं है? **{active_dish}** में **2–3 चम्मच मिल्क पाउडर या कद्दूकस पनीर** डाल दो, वही हलवाई वाला स्वाद आएगा।\n"
                "💡 दादी का नुस्खा: मिल्क पाउडर को पहले 2 चम्मच गुनगुने दूध में घोलकर डालो ताकि गांठें न पड़ें!"
            ),
            "Hinglish": (
                f"Khoya nahi hai to koi baat nahi beta! **{active_dish}** me **2–3 chammach milk powder ya kaddukas paneer** daal do.\n"
                "💡 Dadi ka Hack: Milk powder ko pehle 2 chammach gungune doodh me ghol kar daalna taaki lumps na banein!"
            ),
        },
    }

    if intent in replies:
        return replies[intent][lang]

    # General loving fallback (jab user kuch bilkul alag puche)
    fallback = {
        "English": (
            f"Beta, for **{active_dish}**, always taste before serving and adjust salt/spices slowly on low flame.\n"
            "💡 Dadi's Hack: Ask me specifically about cooker, ghee, sugar, induction, mixer, calories, time, or steps!"
        ),
        "Hindi": (
            f"बेटा, **{active_dish}** बनाते समय हमेशा धीमी आंच रखो और परोसने से पहले नमक-मसाला थोड़ा चख कर बैलेंस कर लो।\n"
            "💡 दादी का नुस्खा: मुझसे कड़ाही/कुकर, घी, चीनी, इंडक्शन, मिक्सी, कैलोरी, समय या स्टेप्स के बारे में सीधे पूछ सकते हो!"
        ),
        "Hinglish": (
            f"Beta, **{active_dish}** banate waqt aanch hamesha dheemi rakho aur serve karne se pehle namak-masala taste kar lena.\n"
            "💡 Dadi ka Hack: Mujhse cooker, ghee, cheeni, induction, mixer, calories, time ya steps ke baare me seedha puch sakte ho!"
        ),
    }
    return fallback[lang]