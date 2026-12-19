import re

# Hindi (Devanagari) + English dono ke liye safe word boundary
_WB_L = r"(?<![A-Za-z0-9\u0900-\u097F])"
_WB_R = r"(?![A-Za-z0-9\u0900-\u097F])"


def _make_ing(
    ing_id, keywords, en, hi, hing, base_g, unit, cal100, prot100, price100,
    min_price, pantry=False, store_type="kirana", skip_grocery=False, role="main",
):
    """Compact helper jo 60+ ingredients ko clean 3-language format me banayega."""
    store_map = {
        "sabzi": {"English": "Blinkit / Sabzi Mandi", "Hindi": "Blinkit / सब्ज़ी मंडी", "Hinglish": "Blinkit / Sabzi Mandi"},
        "dairy": {"English": "Blinkit / Dairy", "Hindi": "Blinkit / डेयरी", "Hinglish": "Blinkit / Dairy"},
        "quick": {"English": "Blinkit / Zepto", "Hindi": "Blinkit / Zepto", "Hinglish": "Blinkit / Zepto"},
        "kirana": {"English": "Local Kirana / Blinkit", "Hindi": "किराना / Blinkit", "Hinglish": "Local Kirana / Blinkit"},
        "kitchen": {"English": "Kitchen", "Hindi": "किचन", "Hinglish": "Kitchen"},
    }
    return {
        "id": ing_id,
        "keywords": keywords,
        "names": {"English": en, "Hindi": hi, "Hinglish": hing},
        "base_grams": base_g,
        "unit": unit,
        "cal_per_100": cal100,
        "protein_per_100": prot100,
        "price_per_100": price100,
        "min_price": min_price,
        "pantry_basic": pantry,
        "skip_grocery": skip_grocery,
        "store": store_map.get(store_type, store_map["kirana"]),
        "role": role,  # fat | tadka | aromatic | main | liquid | spice | sweet | garnish
    }


# ==========================================
# 1. EXPANDED INDIAN KITCHEN DATABASE (60+ INGREDIENTS)
# ==========================================
INGREDIENT_DB = [
    # --- Sweets, Halwa, Kheer & Dairy ---
    _make_ing("gajar", ["गाजर", "gajar", "gaajar", "carrot", "carrots"], "Red Carrots (Gajar)", "लाल गाजर", "Gajar (Carrots)", 160, "g", 41, 0.9, 8, 20, False, "sabzi", role="main"),
    _make_ing("milk", ["दूध", "doodh", "dudh", "milk"], "Full Cream Milk", "फुल क्रीम दूध", "Doodh (Milk)", 250, "ml", 62, 3.2, 7, 20, False, "dairy", role="liquid"),
    _make_ing("khoya", ["खोया", "मावा", "khoya", "mava", "mawa"], "Khoya (Mawa)", "खोया (मावा)", "Khoya (Mawa)", 80, "g", 421, 14.6, 45, 40, False, "dairy", role="sweet"),
    _make_ing("malai", ["मलाई", "क्रीम", "malai", "cream"], "Fresh Malai / Cream", "ताज़ा मलाई", "Malai / Cream", 30, "g", 340, 2.5, 40, 20, False, "dairy", role="sweet"),
    _make_ing("curd", ["दही", "dahi", "curd", "yogurt"], "Fresh Curd (Dahi)", "ताज़ा दही", "Dahi (Curd)", 80, "g", 60, 3.5, 12, 15, False, "dairy", role="liquid"),
    _make_ing("paneer", ["पनीर", "paneer", "cottage cheese"], "Fresh Paneer", "ताज़ा पनीर", "Fresh Paneer", 150, "g", 265, 18.3, 48, 70, False, "dairy", role="main"),
    _make_ing("ghee", ["घी", "मक्खन", "ghee", "butter"], "Desi Ghee", "देसी घी", "Desi Ghee", 10, "g", 900, 0.0, 75, 15, True, "dairy", role="fat"),
    _make_ing("sugar", ["चीनी", "शक्कर", "cheeni", "chini", "shakkar", "sugar"], "Sugar", "चीनी", "Cheeni (Sugar)", 40, "g", 387, 0.0, 6, 10, True, "kirana", role="sweet"),
    _make_ing("jaggery", ["गुड़", "gud", "gur", "jaggery"], "Jaggery (Gud)", "गुड़", "Gud (Jaggery)", 40, "g", 383, 0.4, 10, 15, True, "kirana", role="sweet"),
    _make_ing("dry_fruits", ["काजू", "बादाम", "किशमिश", "पिस्ता", "ड्राई फ्रूट", "ड्राई फ्रूट्स", "मेवे", "kaju", "badam", "kishmish", "pista", "dry fruit", "dry fruits", "almond", "cashew"], "Mixed Dry Fruits", "सूखे मेवे (काजू/बादाम)", "Dry Fruits (Kaju/Badam)", 15, "g", 580, 18.0, 95, 25, False, "kirana", role="garnish"),
    _make_ing("coconut", ["नारियल", "खोपरा", "nariyal", "khopra", "coconut"], "Coconut (Nariyal)", "नारियल", "Nariyal (Coconut)", 25, "g", 354, 3.3, 25, 15, False, "kirana", role="garnish"),
    _make_ing("sevaiyan", ["सेवई", "सेवइयां", "सेवईयां", "sevai", "sevaiyan", "vermicelli"], "Vermicelli (Sevaiyan)", "सेवइयां", "Sevaiyan", 80, "g", 352, 11.0, 14, 20, False, "quick", role="main"),

    # --- Grains, Flours, Pulses & Breakfast ---
    _make_ing("suji", ["सूजी", "रवा", "suji", "sooji", "rava", "semolina"], "Semolina (Suji)", "सूजी (रवा)", "Suji (Rava)", 80, "g", 360, 12.0, 10, 18, False, "quick", role="main"),
    _make_ing("poha", ["पोहा", "चिवड़ा", "poha", "chivda", "flattened rice"], "Flattened Rice (Poha)", "पोहा", "Poha", 80, "g", 350, 7.0, 12, 20, False, "quick", role="main"),
    _make_ing("sabudana", ["साबूदाना", "sabudana", "sago", "tapioca"], "Sabudana (Sago)", "साबूदाना", "Sabudana", 80, "g", 358, 0.2, 14, 20, False, "quick", role="main"),
    _make_ing("rice", ["चावल", "बासमती", "chawal", "rice", "basmati"], "Basmati Rice", "चावल", "Chawal (Rice)", 80, "g", 356, 7.0, 14, 20, False, "kirana", role="main"),
    _make_ing("atta", ["आटा", "गेहूं", "atta", "aata", "wheat flour"], "Wheat Flour (Atta)", "गेहूं का आटा", "Atta (Wheat Flour)", 80, "g", 340, 12.0, 6, 15, False, "kirana", role="main"),
    _make_ing("maida", ["मैदा", "maida", "all purpose flour"], "Refined Flour (Maida)", "मैदा", "Maida", 80, "g", 364, 10.0, 7, 15, False, "kirana", role="main"),
    _make_ing("besan", ["बेसन", "besan", "gram flour"], "Gram Flour (Besan)", "बेसन", "Besan", 80, "g", 387, 22.0, 12, 18, False, "kirana", role="main"),
    _make_ing("daliya", ["दलिया", "daliya", "dalia", "broken wheat"], "Broken Wheat (Daliya)", "दलिया", "Daliya", 80, "g", 342, 12.0, 10, 18, False, "kirana", role="main"),
    _make_ing("oats", ["ओट्स", "oats"], "Rolled Oats", "ओट्स", "Oats", 60, "g", 389, 16.9, 22, 25, False, "quick", role="main"),
    _make_ing("bread", ["ब्रेड", "पाव", "bread", "pav", "bun"], "Bread / Pav", "ब्रेड / पाव", "Bread / Pav", 100, "g", 265, 9.0, 15, 25, False, "quick", role="main"),
    _make_ing("noodles", ["मैगी", "नूडल्स", "maggi", "noodles"], "Noodles / Maggi", "नूडल्स / मैगी", "Noodles / Maggi", 70, "g", 420, 8.5, 20, 15, False, "quick", role="main"),
    # Special verb-guard ensures "namak daal do" never matches Dal (Lentils)
    _make_ing("dal", ["दाल", "तुअर दाल", "अरहर दाल", "मूंग दाल", "मसूर दाल", "उड़द दाल", "चना दाल", "toor dal", "arhar dal", "moong dal", "masoor dal", "urad dal", "chana dal", "dal tadka", "dal fry", "lentil", "lentils", "dal", "daal"], "Dal (Lentils)", "दाल", "Dal (Lentils)", 80, "g", 343, 22.0, 18, 20, False, "kirana", role="main"),
    _make_ing("rajma", ["राजमा", "rajma", "kidney beans"], "Rajma (Kidney Beans)", "राजमा", "Rajma", 80, "g", 333, 22.5, 18, 25, False, "kirana", role="main"),
    _make_ing("chole", ["छोले", "काबुली चना", "चना", "chole", "chhole", "chana", "chickpeas"], "Chickpeas (Chole)", "छोले (चना)", "Chole / Chana", 80, "g", 364, 19.0, 18, 25, False, "kirana", role="main"),
    _make_ing("peanuts", ["मूंगफली", "सींगदाना", "mungfali", "moongfali", "peanut", "peanuts", "singdana"], "Peanuts", "मूंगफली", "Moongfali (Peanuts)", 20, "g", 567, 25.8, 22, 15, False, "kirana", role="tadka"),
    _make_ing("soyabean", ["सोयाबीन", "सोया", "soya", "soyabean", "soya chunks"], "Soya Chunks", "सोयाबीन बरी", "Soya Chunks", 50, "g", 345, 52.0, 20, 20, False, "quick", role="main"),
    _make_ing("egg", ["अंडा", "अंडे", "anda", "ande", "egg", "eggs"], "Eggs", "अंडे", "Eggs (Ande)", 100, "g", 155, 13.0, 16, 16, False, "quick", role="main"),

    # --- Everyday Indian Vegetables ---
    _make_ing("onion", ["प्याज", "प्याज़", "कांदा", "pyaz", "pyaaz", "onion", "onions", "kanda"], "Onion", "प्याज़", "Pyaz (Onion)", 80, "g", 40, 1.1, 6, 10, False, "sabzi", role="aromatic"),
    _make_ing("tomato", ["टमाटर", "tamatar", "tomato", "tomatoes"], "Tomato", "टमाटर", "Tamatar (Tomato)", 90, "g", 18, 0.9, 7, 10, False, "sabzi", role="aromatic"),
    _make_ing("potato", ["आलू", "aloo", "aaloo", "potato", "potatoes"], "Potato", "आलू", "Aloo (Potato)", 100, "g", 77, 2.0, 5, 10, False, "sabzi", role="main"),
    _make_ing("peas", ["मटर", "matar", "peas"], "Green Peas", "हरी मटर", "Hari Matar", 40, "g", 81, 5.4, 14, 15, False, "sabzi", role="main"),
    _make_ing("palak", ["पालक", "palak", "spinach"], "Spinach (Palak)", "पालक", "Palak (Spinach)", 150, "g", 23, 2.9, 10, 20, False, "sabzi", role="main"),
    _make_ing("bhindi", ["भिंडी", "भिन्डी", "bhindi", "okra", "ladyfinger"], "Okra (Bhindi)", "भिंडी", "Bhindi", 150, "g", 33, 1.9, 10, 20, False, "sabzi", role="main"),
    _make_ing("gobhi", ["गोभी", "फूलगोभी", "पत्तागोभी", "gobhi", "gobi", "cauliflower", "cabbage"], "Cauliflower / Cabbage", "गोभी", "Gobhi", 150, "g", 25, 1.9, 8, 20, False, "sabzi", role="main"),
    _make_ing("capsicum", ["शिमला मिर्च", "शिमला", "shimla mirch", "shimla", "capsicum", "bell pepper"], "Capsicum (Shimla Mirch)", "शिमला मिर्च", "Shimla Mirch", 80, "g", 20, 0.9, 12, 15, False, "sabzi", role="main"),
    _make_ing("lauki", ["लौकी", "घिया", "कद्दू", "lauki", "ghiya", "bottle gourd", "kaddu"], "Bottle Gourd (Lauki)", "लौकी / घिया", "Lauki (Ghiya)", 180, "g", 15, 0.6, 6, 15, False, "sabzi", role="main"),
    _make_ing("baingan", ["बैंगन", "बैगन", "baingan", "baigan", "brinjal", "eggplant"], "Brinjal (Baingan)", "बैंगन", "Baingan", 150, "g", 25, 1.0, 8, 15, False, "sabzi", role="main"),
    _make_ing("methi", ["मेथी", "methi", "fenugreek"], "Fenugreek (Methi)", "मेथी", "Methi", 50, "g", 49, 4.4, 12, 15, False, "sabzi", role="main"),
    _make_ing("beans", ["बीन्स", "फली", "beans", "french beans"], "Green Beans", "हरी बीन्स", "Beans", 80, "g", 31, 1.8, 12, 15, False, "sabzi", role="main"),
    _make_ing("corn", ["भुट्टा", "कॉर्न", "मक्का", "corn", "sweet corn", "makka"], "Sweet Corn", "स्वीट कॉर्न", "Sweet Corn", 60, "g", 86, 3.2, 18, 20, False, "quick", role="main"),
    _make_ing("mushroom", ["मशरूम", "mushroom", "mushrooms"], "Mushrooms", "मशरूम", "Mushroom", 100, "g", 22, 3.1, 35, 45, False, "quick", role="main"),
    _make_ing("ginger", ["अदरक", "adrak", "ginger"], "Ginger", "अदरक", "Adrak (Ginger)", 10, "g", 80, 1.8, 25, 10, False, "sabzi", role="aromatic"),
    _make_ing("garlic", ["लहसुन", "lahsun", "lehsun", "garlic"], "Garlic", "लहसुन", "Lahsun (Garlic)", 10, "g", 149, 6.4, 35, 10, False, "sabzi", role="aromatic"),
    _make_ing("chilli", ["हरी मिर्च", "लाल मिर्च", "मिर्च", "मिर्ची", "mirch", "mirchi", "chilli", "chili"], "Green/Red Chilli", "हरी / लाल मिर्च", "Hari / Lal Mirch", 5, "g", 40, 2.0, 20, 5, True, "sabzi", role="aromatic"),
    _make_ing("coriander", ["हरा धनिया", "धनिया पत्ता", "धनिया", "dhaniya", "dhania", "coriander"], "Fresh Coriander (Dhaniya)", "हरा धनिया", "Hara Dhaniya", 15, "g", 23, 2.1, 25, 10, False, "sabzi", role="garnish"),
    _make_ing("curry_leaves", ["कड़ी पत्ता", "कढ़ी पत्ता", "मीठा नीम", "kari patta", "kadi patta", "curry leaves"], "Curry Leaves", "कड़ी पत्ता", "Kadi Patta", 5, "g", 108, 6.0, 40, 5, False, "sabzi", role="tadka"),
    _make_ing("mint", ["पुदीना", "pudina", "mint"], "Fresh Mint (Pudina)", "पुदीना", "Pudina (Mint)", 15, "g", 44, 3.3, 25, 10, False, "sabzi", role="garnish"),
    _make_ing("lemon", ["नींबू", "nimbu", "neembu", "lemon"], "Lemon", "नींबू", "Nimbu (Lemon)", 15, "g", 29, 1.1, 20, 5, False, "sabzi", role="garnish"),

    # --- Oils, Spices, Beverages & Basics ---
    _make_ing("oil", ["तेल", "रिफाइंड", "सरसों का तेल", "oil", "tel", "refined", "mustard oil"], "Cooking Oil", "कुकिंग तेल", "Cooking Oil", 10, "ml", 884, 0.0, 18, 10, True, "kirana", role="fat"),
    _make_ing("salt", ["नमक", "सेंधा नमक", "काला नमक", "namak", "salt"], "Salt", "नमक", "Namak (Salt)", 5, "g", 0, 0.0, 3, 5, True, "kirana", role="spice"),
    _make_ing("haldi", ["हल्दी", "haldi", "turmeric"], "Turmeric (Haldi)", "हल्दी पाउडर", "Haldi (Turmeric)", 2.5, "g", 312, 9.0, 35, 5, True, "kirana", role="spice"),
    _make_ing("jeera", ["जीरा", "jeera", "jira", "cumin"], "Cumin Seeds (Jeera)", "जीरा", "Jeera (Cumin)", 2.5, "g", 375, 18.0, 55, 5, True, "kirana", role="tadka"),
    _make_ing("mustard", ["राई", "सरसों", "rai", "mustard seeds", "mustard"], "Mustard Seeds (Rai)", "राई", "Rai (Mustard)", 2.5, "g", 508, 26.0, 20, 5, True, "kirana", role="tadka"),
    _make_ing("hing", ["हींग", "हिंग", "hing", "heeng", "asafoetida"], "Asafoetida (Hing)", "हींग", "Hing", 1, "g", 297, 4.0, 150, 5, True, "kirana", role="tadka"),
    _make_ing("ajwain", ["अजवाइन", "अजवायन", "ajwain", "carom"], "Carom Seeds (Ajwain)", "अजवाइन", "Ajwain", 2.5, "g", 305, 16.0, 45, 5, True, "kirana", role="tadka"),
    _make_ing("saunf", ["सौंफ", "saunf", "fennel"], "Fennel Seeds (Saunf)", "सौंफ", "Saunf", 5, "g", 345, 15.8, 45, 5, True, "kirana", role="tadka"),
    _make_ing("garam_masala", ["गरम मसाला", "पाव भाजी मसाला", "चाट मसाला", "मसाला", "garam masala", "chaat masala", "masala"], "Garam Masala / Spices", "गरम मसाला", "Garam Masala", 5, "g", 379, 15.0, 80, 5, True, "kirana", role="spice"),
    _make_ing("amchur", ["अमचूर", "खटाई", "amchur", "amchoor", "dry mango"], "Dry Mango Powder (Amchur)", "अमचूर पाउडर", "Amchur Powder", 2.5, "g", 320, 3.0, 60, 5, True, "kirana", role="spice"),
    _make_ing("kasuri_methi", ["कसूरी मेथी", "kasuri methi", "kasoori methi"], "Kasuri Methi", "कसूरी मेथी", "Kasuri Methi", 5, "g", 323, 23.0, 90, 10, True, "kirana", role="garnish"),
    _make_ing("elaichi", ["इलायची", "elaichi", "ilaychi", "cardamom"], "Cardamom (Elaichi)", "इलायची", "Elaichi", 2, "g", 311, 10.8, 250, 10, True, "kirana", role="garnish"),
    _make_ing("kesar", ["केसर", "kesar", "saffron"], "Saffron (Kesar)", "केसर", "Kesar (Saffron)", 1, "g", 310, 11.0, 300, 25, False, "kirana", role="garnish"),
    _make_ing("tea", ["चाय पत्ती", "चायपत्ती", "चाय", "chai patti", "tea leaves", "tea"], "Tea Leaves (Chai Patti)", "चाय पत्ती", "Chai Patti", 10, "g", 10, 0.0, 55, 10, True, "kirana", role="main"),
    _make_ing("sev", ["रतलामी सेव", "आलू भुजिया", "भुजिया", "नमकीन", "ratlami sev", "bhujia", "namkeen"], "Sev / Namkeen", "सेव / नमकीन", "Ratlami Sev / Namkeen", 25, "g", 520, 12.0, 30, 15, False, "quick", role="garnish"),
    _make_ing("water", ["पानी", "paani", "pani", "water"], "Water", "पानी", "Paani (Water)", 250, "ml", 0, 0.0, 0, 0, True, "kitchen", skip_grocery=True, role="liquid"),
]

# Verb helpers that prove Hinglish "dal"/"daal" means "add/put", NOT Lentils
_DAL_VERB_FOLLOWERS = (
    r"(?:do|de|dena|dijiye|dije|kar|ke|lo|lein|le|diya|diye|na|ne|te|ti|"
    r"rahe|raha|rahi|enge|unga|ungi|ke\s+baad)"
)


def _find_keyword_positions(text_lower, kw, ing_id=None):
    """Finds valid match positions while blocking 'namak daal do' -> Dal false positives."""
    positions = []
    for m in re.finditer(rf"{_WB_L}{re.escape(kw)}{_WB_R}", text_lower):
        if ing_id == "dal" and kw in ("dal", "daal"):
            after = text_lower[m.end(): m.end() + 18].lstrip()
            if re.match(rf"^(?:{_DAL_VERB_FOLLOWERS}){_WB_R}", after):
                continue
        positions.append(m.start())
    return positions


def _has_word(text, kw, ing_id=None):
    return len(_find_keyword_positions(text, kw, ing_id=ing_id)) > 0


# ==========================================
# 2. SMART UNIVERSAL DISH DETECTION (FALSE-POSITIVE FREE)
# ==========================================
COMBO_DISH_RULES = [
    ("Gajar Halwa", ["gajar", "gaajar", "गाजर", "carrot"], ["doodh", "दूध", "milk", "cheeni", "चीनी", "sugar", "khoya", "खोया", "mawa", "halwa", "हलवा", "ghee", "घी"]),
    ("Palak Paneer", ["palak", "पालक", "spinach"], ["paneer", "पनीर"]),
    ("Matar Paneer", ["matar", "मटर", "peas"], ["paneer", "पनीर"]),
    ("Aloo Gobhi", ["aloo", "आलू", "potato"], ["gobhi", "गोभी", "cauliflower"]),
    ("Aloo Matar", ["aloo", "आलू", "potato"], ["matar", "मटर", "peas"]),
    ("Rice Kheer", ["chawal", "चावल", "rice"], ["doodh", "दूध", "milk", "cheeni", "चीनी", "kheer", "खीर"]),
    ("Sevaiyan Kheer", ["sevai", "sevaiyan", "सेवई", "सेवइयां", "vermicelli"], ["doodh", "दूध", "milk", "cheeni", "चीनी"]),
    ("Suji Halwa", ["suji", "sooji", "rava", "सूजी", "रवा"], ["cheeni", "चीनी", "sugar", "halwa", "हलवा", "gud", "गुड़"]),
    ("Suji Upma", ["suji", "sooji", "rava", "सूजी", "रवा"], ["rai", "राई", "kari patta", "kadi patta", "कड़ी पत्ता", "pyaz", "प्याज़", "namak", "नमक", "upma", "उपमा"]),
    ("Sabudana Khichdi", ["sabudana", "साबूदाना", "sago"], ["moongfali", "mungfali", "मूंगफली", "aloo", "आलू", "jeera", "जीरा", "khichdi", "खिचड़ी"]),
    ("Dal Khichdi", ["दाल", "toor dal", "moong dal", "arhar dal"], ["chawal", "चावल", "rice", "khichdi", "खिचड़ी"]),
    ("Besan Chilla", ["besan", "बेसन"], ["pyaz", "प्याज़", "tamatar", "टमाटर", "chilla", "चीला", "cheela"]),
    ("Kadhi Pakoda", ["besan", "बेसन"], ["dahi", "दही", "curd", "kadhi", "कढ़ी"]),
    ("Aloo Paratha", ["atta", "आटा", "paratha", "पराठा"], ["aloo", "आलू", "potato"]),
]

SINGLE_DISH_SIGNATURES = [
    ("Gajar Halwa", ["gajar halwa", "गाजर का हलवा", "गाजर हलवा", "halwa", "हलवा"]),
    ("Indori Poha", ["poha", "पोहा", "chivda", "चिवड़ा"]),
    ("Suji Upma", ["upma", "उपमा", "suji", "सूजी", "rava", "रवा"]),
    ("Kadhai Paneer", ["kadhai paneer", "कड़ाही पनीर", "paneer", "पनीर"]),
    ("Chole Masala", ["chole", "chhole", "छोले", "काबुली चना"]),
    ("Rajma Chawal", ["rajma", "राजमा"]),
    ("Bhindi Masala", ["bhindi", "भिंडी", "okra"]),
    ("Lauki ki Sabzi", ["lauki", "लौकी", "ghiya", "घिया"]),
    ("Baingan Bharta", ["baingan", "बैंगन", "brinjal"]),
    ("Pav Bhaji", ["pav bhaji", "पाव भाजी"]),
    ("Veg Pulao / Biryani", ["biryani", "बिरयानी", "pulao", "पुलाव"]),
    ("Dal Tadka", ["dal tadka", "dal fry", "दाल तड़का", "दाल", "toor dal", "moong dal", "arhar dal", "masoor dal", "तुअर दाल", "मूंग दाल"]),
    ("Masala Maggi / Noodles", ["maggi", "मैगी", "noodles", "नूडल्स"]),
    ("Egg Bhurji / Omelette", ["omelette", "bhurji", "अंडा", "अंडे", "egg"]),
    ("Masala Chai", ["masala chai", "chai patti", "चाय पत्ती", "chai", "चाय"]),
]


def detect_dish_from_text(transcript_text, fallback_dish="Home Recipe"):
    """Kisi bhi Indian recipe ke text se accurately dish pehchanega (false positives fixed)."""
    text = (transcript_text or "").lower()
    if not text.strip():
        return fallback_dish

    for dish_name, group_a, group_b in COMBO_DISH_RULES:
        if any(_has_word(text, a) for a in group_a) and any(_has_word(text, b) for b in group_b):
            return dish_name

    best_dish = None
    best_score = 0
    for dish_name, keywords in SINGLE_DISH_SIGNATURES:
        score = sum(
            1 for kw in keywords
            if _has_word(text, kw, ing_id="dal" if dish_name == "Dal Tadka" else None)
        )
        if score > best_score:
            best_score = score
            best_dish = dish_name

    return best_dish if best_dish else fallback_dish


# ==========================================
# 3. ANDAAZ -> EXACT GRAMS CONVERTER (NO VERB CORRUPTION)
# ==========================================
DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

WORD_TO_NUM = {
    "aadha": 0.5, "aadhi": 0.5, "half": 0.5, "आधा": 0.5, "आधी": 0.5,
    "ek": 1.0, "one": 1.0, "एक": 1.0,
    "dedh": 1.5, "डेढ़": 1.5,
    "do": 2.0, "two": 2.0, "दो": 2.0,
    "teen": 3.0, "three": 3.0, "तीन": 3.0,
    "char": 4.0, "chaar": 4.0, "four": 4.0, "चार": 4.0,
    "paanch": 5.0, "panch": 5.0, "five": 5.0, "पांच": 5.0, "पाँच": 5.0,
    "chhe": 6.0, "six": 6.0, "छह": 6.0,
}

_QTY_ALT = (
    r"\d+(?:\.\d+)?|aadha|aadhi|half|ek|one|dedh|do|two|teen|three|"
    r"char|chaar|four|paanch|panch|five|chhe|six|"
    r"आधा|आधी|एक|डेढ़|दो|तीन|चार|पांच|पाँच|छह"
)

_NON_WEIGHT_FOLLOWERS = {
    "pakao", "pakne", "pakayein", "paka", "bhuno", "bhoon", "bhoono", "garam",
    "thanda", "der", "time", "soft", "golden", "brown", "mix", "chalao", "rakh",
    "rakho", "hone", "cook", "roast", "fry", "simmer", "boil", "wait", "let",
    "zyada", "kam", "aur", "saaf", "halka", "crispy", "dry", "sookhne", "sookh",
    "पकने", "पकाएं", "पकाओ", "भूनो", "भूनें", "गरम", "ठंडा", "देर", "मिलाएं",
    "चलाएं", "नरम", "सुनहरा", "सूखने", "होने", "रख", "ज्यादा", "कम", "और",
}

_DO_VERB_PRECEDERS = {"daal", "dal", "kar", "rakh", "hone", "pakne", "chod", "chhod", "band", "mila", "bhoon"}

# Clause boundaries so quantity from one ingredient NEVER bleeds into the next ingredient
_CLAUSE_SPLIT_RE = re.compile(
    rf"[,.;:!?\n।]|{_WB_L}(?:aur|and|ya|or|phir|fir|then|with|और|एवं|तथा|फिर|व){_WB_R}",
    flags=re.IGNORECASE,
)


def _fmt_num(val):
    val = round(float(val), 1)
    return str(int(val)) if val.is_integer() else str(val)


def _parse_qty_token(token):
    if not token:
        return 1.0
    tok = token.translate(DEVANAGARI_DIGITS).strip().lower()
    if tok in WORD_TO_NUM:
        return WORD_TO_NUM[tok]
    try:
        return float(tok)
    except ValueError:
        return 1.0


def _capitalize_first(sentence):
    if not sentence:
        return ""
    return sentence[0].upper() + sentence[1:]


def convert_andaaz_in_instructions(text, servings=1, language="Hinglish"):
    """
    Safely replaces ingredient andaaz quantities with exact grams/ml
    WITHOUT corrupting verbs like 'thoda pakne do' or 'thoda bhuno'.
    """
    if not text or not text.strip():
        return ""

    out = text.translate(DEVANAGARI_DIGITS)

    thoda_pat = rf"{_WB_L}(?:thoda\s*sa|thodi\s*si|thode\s*se|thoda|thodi|thode|a\s+little|little\s+bit|थोड़ा\s*सा|थोड़ी\s*सी|थोड़े\s*से|थोड़ा|थोड़ी|थोड़े){_WB_R}(\s+)([A-Za-z\u0900-\u097F]+)"
    thoda_tpl = {
        "English": "{v} g (1/2 tsp)",
        "Hindi": "{v} ग्राम (1/2 चम्मच)",
        "Hinglish": "{v} g (1/2 tsp)",
    }.get(language, "{v} g (1/2 tsp)")

    def _repl_thoda(m):
        next_word = m.group(2).strip().lower()
        if next_word in _NON_WEIGHT_FOLLOWERS:
            return m.group(0)
        val = _fmt_num(2.5 * servings)
        return f"{thoda_tpl.format(v=val)}{m.group(1)}{m.group(2)}"

    out = re.sub(thoda_pat, _repl_thoda, out, flags=re.IGNORECASE)

    unit_rules = [
        (
            rf"{_WB_L}(?:chutki\s*bhar|ek\s+chutki|a\s+pinch\s+of|pinch\s+of|chutki|चुटकी\s*भर|एक\s+चुटकी|चुटकी){_WB_R}",
            1.0,
            {"English": "{v} g (1 pinch)", "Hindi": "{v} ग्राम (1 चुटकी)", "Hinglish": "{v} g (1 chutki)"},
            False,
        ),
        (
            rf"{_WB_L}(?:swad\s*anusar|swadanusar|to\s+taste|स्वादानुसार|स्वाद\s*अनुसार){_WB_R}",
            5.0,
            {"English": "{v} g (to taste)", "Hindi": "{v} ग्राम (स्वादानुसार)", "Hinglish": "{v} g (swad anusar)"},
            False,
        ),
        (
            rf"{_WB_L}(?:({_QTY_ALT})\s+)?(?:katori|bowl|bowls|कटोरी){_WB_R}",
            80.0,
            {"English": "{v} g", "Hindi": "{v} ग्राम", "Hinglish": "{v} g"},
            True,
        ),
        (
            rf"{_WB_L}(?:({_QTY_ALT})\s+)?(?:mutthi|handful|मुट्ठी){_WB_R}",
            15.0,
            {"English": "{v} g", "Hindi": "{v} ग्राम", "Hinglish": "{v} g"},
            True,
        ),
        (
            rf"{_WB_L}(?:({_QTY_ALT})\s+)?(?:chammach|chamach|spoon|spoons|tsp|tbsp|चम्मच){_WB_R}",
            5.0,
            {"English": "{v} g", "Hindi": "{v} ग्राम", "Hinglish": "{v} g"},
            True,
        ),
        (
            rf"{_WB_L}(?:({_QTY_ALT})\s+)?(?:cup|cups|कप){_WB_R}",
            120.0,
            {"English": "{v} g", "Hindi": "{v} ग्राम", "Hinglish": "{v} g"},
            True,
        ),
        (
            rf"{_WB_L}(?:({_QTY_ALT})\s+)?(?:glass|गिलास){_WB_R}",
            250.0,
            {"English": "{v} ml", "Hindi": "{v} मिली", "Hinglish": "{v} ml"},
            True,
        ),
    ]

    for pattern, base_val, tpl_map, has_qty_group in unit_rules:
        tpl = tpl_map.get(language, tpl_map["Hinglish"])

        def _repl(match, _base=base_val, _tpl=tpl, _has_q=has_qty_group):
            qty = _parse_qty_token(match.group(1)) if _has_q else 1.0
            scaled_val = _fmt_num(_base * qty * servings)
            return _tpl.format(v=scaled_val)

        out = re.sub(pattern, _repl, out, flags=re.IGNORECASE)

    return out


# ==========================================
# 4. UNKNOWN-INGREDIENT AUTO CATCHER
# ==========================================
NON_INGREDIENT_WORDS = {
    "aur", "or", "and", "ya", "daal", "daalo", "dalo", "dal", "dale", "daalein",
    "pakao", "pakayein", "bhuno", "milao", "karo", "kar", "ke", "ki", "ka", "ko",
    "me", "mein", "par", "pe", "se", "tak", "lo", "lein", "le", "add", "cook",
    "mix", "roast", "fry", "boil", "put", "with", "in", "on", "to", "for", "of",
    "the", "a", "an", "into", "then", "phir", "fir", "baad", "usme", "isme",
    "garam", "dheemi", "aanch", "minute", "min", "mins", "kadhai", "cooker",
    "bhar", "sa", "si", "bhi", "hi", "hai", "hain", "hoga", "dena", "rakh",
    "और", "या", "डालो", "डालें", "पकाओ", "पकाएं", "भूनो", "मिलाओ", "करो",
    "के", "की", "का", "को", "में", "पर", "से", "तक", "लो", "लें", "फिर",
    "बाद", "उसमें", "गरम", "धीमी", "आंच", "मिनट", "कड़ाही", "भर", "सा", "सी",
    "मिक्स", "अच्छे", "हो", "जाए", "लिए", "लेंगे", "देंगे", "देना",
}

UNKNOWN_UNIT_GRAMS = {
    "katori": (80.0, "g"), "bowl": (80.0, "g"), "कटोरी": (80.0, "g"),
    "cup": (120.0, "g"), "cups": (120.0, "g"), "कप": (120.0, "g"),
    "mutthi": (15.0, "g"), "handful": (15.0, "g"), "मुट्ठी": (15.0, "g"),
    "chammach": (5.0, "g"), "chamach": (5.0, "g"), "spoon": (5.0, "g"),
    "spoons": (5.0, "g"), "tsp": (5.0, "g"), "tbsp": (10.0, "g"), "चम्मच": (5.0, "g"),
    "glass": (250.0, "ml"), "गिलास": (250.0, "ml"),
    "packet": (100.0, "g"), "pack": (100.0, "g"), "पैकेट": (100.0, "g"),
    "chutki": (1.0, "g"), "pinch": (1.0, "g"), "चुटकी": (1.0, "g"),
}


def _catch_unknown_ingredients(text, already_matched_keywords, servings=1):
    if not text or not text.strip():
        return [], []

    clean_txt = text.translate(DEVANAGARI_DIGITS)
    unit_alts = "|".join(re.escape(u) for u in UNKNOWN_UNIT_GRAMS.keys())
    pattern = (
        rf"{_WB_L}(?:({_QTY_ALT})\s+)?({unit_alts})(?:\s+of|\s+भर|\s+bhar)?\s+"
        rf"([A-Za-z\u0900-\u097F]{{3,22}})"
    )

    extra_conversions = []
    extra_grocery = []
    seen_unknown = set()

    for m in re.finditer(pattern, clean_txt, flags=re.IGNORECASE):
        qty = _parse_qty_token(m.group(1))
        unit_word = m.group(2).lower()
        cand_raw = m.group(3).strip()
        cand_low = cand_raw.lower()

        if cand_low in NON_INGREDIENT_WORDS or cand_low in seen_unknown:
            continue
        if any(cand_low == kw for kw in already_matched_keywords):
            continue
        if match_ingredient_info(cand_raw) is not None:
            continue

        seen_unknown.add(cand_low)
        base_g, unit_str = UNKNOWN_UNIT_GRAMS.get(unit_word, (50.0, "g"))
        scaled_g = round(base_g * qty * servings, 1)
        grams_str = f"{_fmt_num(scaled_g)} {unit_str}"

        est_cals = int(round((scaled_g / 100.0) * 180))
        est_price = int(max(15, round((scaled_g / 100.0) * 18)))

        display_name = cand_raw.title() if cand_raw.isascii() else cand_raw
        andaaz_label = f"{_fmt_num(qty)} {unit_word} {display_name}"

        extra_conversions.append({
            "andaaz": andaaz_label,
            "grams": grams_str,
            "calories": est_cals,
            "_role": "main",
            "_names": {"English": display_name, "Hindi": display_name, "Hinglish": display_name},
        })
        extra_grocery.append({
            "Item": display_name,
            "Quantity": grams_str,
            "Price": est_price,
            "Store": "Blinkit / Kirana",
            "pantry_basic": False,
        })

    return extra_conversions, extra_grocery


# ==========================================
# 5. GRAMMAR-PERFECT 3-LANGUAGE RECIPE BUILDER
# ==========================================
def _fmt_list(items, conj="and"):
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} {conj} {items[1]}"
    return ", ".join(items[:-1]) + f", {conj} {items[-1]}"


def _grams_for_lang(grams_str, lang):
    if lang == "Hindi":
        return grams_str.replace(" ml", " मिली").replace(" g", " ग्राम")
    return grams_str


def _detect_cooking_context(raw_text, dish_name, matched_items):
    low = (raw_text or "").lower()
    dish_low = (dish_name or "").lower()
    ids = {item["id"] for item in matched_items}

    uses_cooker = any(_has_word(low, w) for w in ["cooker", "pressure cooker", "कुकर", "प्रेशर कुकर", "seeti", "सीटी", "सिटी", "whistle"])
    uses_tawa = (
        any(_has_word(low, w) for w in ["tawa", "तवा", "paratha", "पराठा", "chilla", "चीला", "roti", "रोटी"])
        or any(w in dish_low for w in ["paratha", "chilla", "dosa", "roti", "omelette"])
    )
    is_sweet = (
        any(w in dish_low for w in ["halwa", "kheer", "ladoo", "barfi", "sweet", "sheera", "payasam"])
        or (bool(ids & {"sugar", "jaggery", "khoya", "sevaiyan"}) and not bool(ids & {"onion", "tomato", "salt", "haldi", "jeera"}))
    )
    is_chai = "chai" in dish_low or "tea" in dish_low or "tea" in ids
    has_soak_or_wash = any(_has_word(low, w) for w in ["dho", "wash", "soak", "bheego", "bhigo", "धो", "भिगो", "भीगे"]) or bool(ids & {"poha", "sabudana", "rajma", "chole"})
    has_grate = any(_has_word(low, w) for w in ["kaddukas", "grate", "कद्दूकस", "ghis", "घिस"]) or ("gajar" in ids and is_sweet)
    has_dry_roast = any(_has_word(low, w) for w in ["dry roast", "bhoon", "bhuno", "roast", "भून", "रोस्ट"]) or ("suji" in ids)

    return {
        "uses_cooker": uses_cooker,
        "uses_tawa": uses_tawa,
        "is_sweet": is_sweet,
        "is_chai": is_chai,
        "has_soak_or_wash": has_soak_or_wash,
        "has_grate": has_grate,
        "has_dry_roast": has_dry_roast,
    }


def _build_structured_steps(dish_name, matched_items, raw_text, servings=1):
    """
    Constructs clean, natural, grammatically verified step-by-step instructions
    in English, Hindi, and Hinglish using exact detected ingredients & scaled grams.
    """
    ctx = _detect_cooking_context(raw_text, dish_name, matched_items)

    def _by_role(role):
        return [it for it in matched_items if it["role"] == role]

    def _fmt_ing_group(items, lang):
        return [f"{_grams_for_lang(it['grams'], lang)} {it['names'].get(lang, it['names']['English'])}" for it in items]

    fats = _by_role("fat")
    tadkas = _by_role("tadka")
    aromatics = _by_role("aromatic")
    mains = _by_role("main")
    liquids = _by_role("liquid")
    spices = _by_role("spice")
    sweets = _by_role("sweet")
    garnishes = _by_role("garnish")

    en_steps, hi_steps, hing_steps = [], [], []

    if ctx["uses_cooker"]:
        vessel = {"English": "a pressure cooker", "Hindi": "प्रेशर कुकर", "Hinglish": "Pressure cooker"}
    elif ctx["uses_tawa"]:
        vessel = {"English": "a hot tawa (griddle)", "Hindi": "गरम तवे", "Hinglish": "Garam tawa"}
    else:
        vessel = {"English": "a heavy-bottomed kadhai (pan)", "Hindi": "कड़ाही", "Hinglish": "Kadhai"}

    # --- SPECIAL CASE 1: MASALA CHAI ---
    if ctx["is_chai"]:
        liq_en = _fmt_list(_fmt_ing_group(liquids, "English")) or f"{_fmt_num(150 * servings)} ml Water and {_fmt_num(150 * servings)} ml Milk"
        liq_hi = _fmt_list(_fmt_ing_group(liquids, "Hindi"), "और") or f"{_fmt_num(150 * servings)} मिली पानी और {_fmt_num(150 * servings)} मिली दूध"
        liq_hing = _fmt_list(_fmt_ing_group(liquids, "Hinglish"), "aur") or f"{_fmt_num(150 * servings)} ml paani aur {_fmt_num(150 * servings)} ml doodh"

        main_en = _fmt_list(_fmt_ing_group(mains + aromatics + sweets + garnishes, "English"))
        main_hi = _fmt_list(_fmt_ing_group(mains + aromatics + sweets + garnishes, "Hindi"), "और")
        main_hing = _fmt_list(_fmt_ing_group(mains + aromatics + sweets + garnishes, "Hinglish"), "aur")

        en_steps = [
            f"Bring {liq_en} to a gentle boil in a saucepan over medium heat.",
            f"Add {main_en or 'tea leaves, crushed ginger, cardamom, and sugar'} and simmer for 4 to 5 minutes until rich and aromatic.",
            f"Strain the {dish_name} into cups and serve piping hot.",
        ]
        hi_steps = [
            f"एक पैन में मध्यम आंच पर {liq_hi} डालकर हल्का उबाल आने दें।",
            f"अब इसमें {main_hi or 'चाय पत्ती, कुटा हुआ अदरक, इलायची और चीनी'} डालकर 4 से 5 मिनट तक धीमी आंच पर उबालें।",
            f"गरमा-गरम {dish_name} को छानकर कप में परोसें।",
        ]
        hing_steps = [
            f"Ek pan mein medium aanch par {liq_hing} daal kar halka ubaal aane dein.",
            f"Ab isme {main_hing or 'chai patti, adrak, elaichi aur cheeni'} daal kar 4 se 5 minute dheemi aanch par ubaalein.",
            f"Garma-garam {dish_name} chhaan kar cups mein paros dein.",
        ]
        return {"English": en_steps, "Hindi": hi_steps, "Hinglish": hing_steps}

    # --- SPECIAL CASE 2: SWEETS (GAJAR HALWA, SUJI HALWA, KHEER) ---
    if ctx["is_sweet"]:
        fat_en = _fmt_list(_fmt_ing_group(fats, "English")) or f"{_fmt_num(10 * servings)} g Desi Ghee"
        fat_hi = _fmt_list(_fmt_ing_group(fats, "Hindi"), "और") or f"{_fmt_num(10 * servings)} ग्राम देसी घी"
        fat_hing = _fmt_list(_fmt_ing_group(fats, "Hinglish"), "aur") or f"{_fmt_num(10 * servings)} g Desi Ghee"

        main_en = _fmt_list(_fmt_ing_group(mains, "English")) or dish_name
        main_hi = _fmt_list(_fmt_ing_group(mains, "Hindi"), "और") or dish_name
        main_hing = _fmt_list(_fmt_ing_group(mains, "Hinglish"), "aur") or dish_name

        prep_en = "Wash and grate " if ctx["has_grate"] else "Prepare "
        prep_hi = "अच्छे से धोकर कद्दूकस किया हुआ " if ctx["has_grate"] else ""
        prep_hing = "acche se dho kar kaddukas kiya hua " if ctx["has_grate"] else ""

        en_steps.append(f"Heat {fat_en} in {vessel['English']} over medium-low heat. {prep_en}{main_en} and roast for 5 to 6 minutes until fragrant.")
        hi_steps.append(f"{vessel['Hindi']} में धीमी-मध्यम आंच पर {fat_hi} गरम करें। अब {prep_hi}{main_hi} डालकर 5 से 6 मिनट तक खुशबू आने तक भूनें।")
        hing_steps.append(f"{vessel['Hinglish']} mein dheemi-medium aanch par {fat_hing} garam karein. Ab {prep_hing}{main_hing} daal kar 5 se 6 minute khushboo aane tak bhoonein.")

        if liquids:
            liq_en = _fmt_list(_fmt_ing_group(liquids, "English"))
            liq_hi = _fmt_list(_fmt_ing_group(liquids, "Hindi"), "और")
            liq_hing = _fmt_list(_fmt_ing_group(liquids, "Hinglish"), "aur")
            if ctx["uses_cooker"]:
                en_steps.append(f"Pour in {liq_en}, close the lid, and pressure cook for 2 whistles. Release pressure and simmer until the liquid reduces.")
                hi_steps.append(f"इसमें {liq_hi} मिलाएं, ढक्कन बंद करके 2 सीटी आने तक पकाएं, फिर धीमी आंच पर गाढ़ा होने तक भूनें।")
                hing_steps.append(f"Isme {liq_hing} milayein, dhakkan band karke 2 seeti lagayein, aur phir dheemi aanch par gaadha hone tak pakayein.")
            else:
                en_steps.append(f"Add {liq_en} and simmer slowly over low heat, stirring occasionally until the liquid is absorbed.")
                hi_steps.append(f"अब इसमें {liq_hi} डालें और धीमी आंच पर बीच-बीच में चलाते हुए दूध सूखने तक पकाएं।")
                hing_steps.append(f"Ab isme {liq_hing} daalein aur dheemi aanch par beech-beech mein chalate hue doodh sookhne tak pakayein.")

        if sweets:
            sw_en = _fmt_list(_fmt_ing_group(sweets, "English"))
            sw_hi = _fmt_list(_fmt_ing_group(sweets, "Hindi"), "और")
            sw_hing = _fmt_list(_fmt_ing_group(sweets, "Hinglish"), "aur")
            en_steps.append(f"Stir in {sw_en} and cook for another 4 to 5 minutes until the {dish_name} turns rich and glossy.")
            hi_steps.append(f"अब {sw_hi} मिलाएं और 4 से 5 मिनट तक लगातार चलाते हुए पकाएं जब तक {dish_name} में बढ़िया चमक न आ जाए।")
            hing_steps.append(f"Ab {sw_hing} milayein aur 4 se 5 minute tak lagatar chalate hue pakayein jab tak {dish_name} rich aur glossy na ho jaye.")

        if garnishes:
            gar_en = _fmt_list(_fmt_ing_group(garnishes, "English"))
            gar_hi = _fmt_list(_fmt_ing_group(garnishes, "Hindi"), "और")
            gar_hing = _fmt_list(_fmt_ing_group(garnishes, "Hinglish"), "aur")
            en_steps.append(f"Finish with {gar_en}, mix well, and serve the {dish_name} warm.")
            hi_steps.append(f"अंत में {gar_hi} मिलाकर अच्छे से चलाएं और गरमा-गरम {dish_name} परोसें।")
            hing_steps.append(f"Aakhir mein {gar_hing} mila kar acche se mix karein aur garma-garam {dish_name} paros dein.")
        else:
            en_steps.append(f"Turn off the heat and serve the {dish_name} warm.")
            hi_steps.append(f"गैस बंद करें और गरमा-गरम {dish_name} परोसें।")
            hing_steps.append(f"Gas band karein aur garma-garam {dish_name} serve karein.")

        return {"English": en_steps, "Hindi": hi_steps, "Hinglish": hing_steps}

    # --- GENERAL SAVORY INDIAN RECIPES ---
    if mains and (ctx["has_soak_or_wash"] or ctx["has_dry_roast"]):
        m_en = _fmt_list(_fmt_ing_group(mains, "English"))
        m_hi = _fmt_list(_fmt_ing_group(mains, "Hindi"), "और")
        m_hing = _fmt_list(_fmt_ing_group(mains, "Hinglish"), "aur")
        if ctx["has_dry_roast"] and any(it["id"] == "suji" for it in mains):
            en_steps.append(f"Dry-roast {m_en} in a pan over low heat for 3 to 4 minutes until lightly aromatic, then set aside.")
            hi_steps.append(f"एक पैन में धीमी आंच पर {m_hi} को 3 से 4 मिनट तक हल्की खुशबू आने तक भूनकर अलग रख लें।")
            hing_steps.append(f"Ek pan mein dheemi aanch par {m_hing} ko 3 se 4 minute halki khushboo aane tak dry-roast karke alag rakh lein.")
        elif ctx["has_soak_or_wash"]:
            en_steps.append(f"Rinse and prepare {m_en} thoroughly, drain excess water, and keep aside.")
            hi_steps.append(f"{m_hi} को साफ पानी से अच्छी तरह धोकर तैयार कर लें और अतिरिक्त पानी निकाल दें।")
            hing_steps.append(f"{m_hing} ko saaf paani se acche se dho kar tayyar kar lein aur extra paani nikaal dein.")

    fat_en = _fmt_list(_fmt_ing_group(fats, "English"))
    fat_hi = _fmt_list(_fmt_ing_group(fats, "Hindi"), "और")
    fat_hing = _fmt_list(_fmt_ing_group(fats, "Hinglish"), "aur")

    tad_en = _fmt_list(_fmt_ing_group(tadkas, "English"))
    tad_hi = _fmt_list(_fmt_ing_group(tadkas, "Hindi"), "और")
    tad_hing = _fmt_list(_fmt_ing_group(tadkas, "Hinglish"), "aur")

    if fats or tadkas:
        f_en = fat_en or f"{_fmt_num(10 * servings)} ml Cooking Oil"
        f_hi = fat_hi or f"{_fmt_num(10 * servings)} मिली कुकिंग तेल"
        f_hing = fat_hing or f"{_fmt_num(10 * servings)} ml Cooking Oil"
        if tadkas:
            en_steps.append(f"Heat {f_en} in {vessel['English']} over medium heat, add {tad_en}, and let them crackle for 30 seconds.")
            hi_steps.append(f"{vessel['Hindi']} में मध्यम आंच पर {f_hi} गरम करें, फिर {tad_hi} डालकर 30 सेकंड तक तड़कने दें।")
            hing_steps.append(f"{vessel['Hinglish']} mein medium aanch par {f_hing} garam karein, phir {tad_hing} daal kar 30 second tadakne dein.")
        else:
            en_steps.append(f"Heat {f_en} in {vessel['English']} over medium heat.")
            hi_steps.append(f"{vessel['Hindi']} में मध्यम आंच पर {f_hi} गरम करें।")
            hing_steps.append(f"{vessel['Hinglish']} mein medium aanch par {f_hing} garam karein.")

    arom_en = _fmt_list(_fmt_ing_group(aromatics, "English"))
    arom_hi = _fmt_list(_fmt_ing_group(aromatics, "Hindi"), "और")
    arom_hing = _fmt_list(_fmt_ing_group(aromatics, "Hinglish"), "aur")

    sp_en = _fmt_list(_fmt_ing_group(spices, "English"))
    sp_hi = _fmt_list(_fmt_ing_group(spices, "Hindi"), "और")
    sp_hing = _fmt_list(_fmt_ing_group(spices, "Hinglish"), "aur")
    only_salt = bool(spices) and all(it["id"] == "salt" for it in spices)

    if aromatics and spices:
        if only_salt:
            en_steps.append(f"Add {arom_en} and sauté for 3 to 4 minutes until softened, then season with {sp_en}.")
            hi_steps.append(f"अब {arom_hi} डालकर 3 से 4 मिनट तक हल्का भूनें और {sp_hi} मिलाएं।")
            hing_steps.append(f"Ab {arom_hing} daal kar 3 se 4 minute halka bhoonein aur {sp_hing} mila dein.")
        else:
            en_steps.append(f"Add {arom_en} and sauté for 3 to 4 minutes until softened. Mix in {sp_en} and cook for 1 minute until aromatic.")
            hi_steps.append(f"अब {arom_hi} डालकर 3 से 4 मिनट तक सुनहरा होने तक भूनें। फिर {sp_hi} मिलाकर 1 मिनट धीमी आंच पर पकाएं।")
            hing_steps.append(f"Ab {arom_hing} daal kar 3 se 4 minute sunehra hone tak bhoonein. Phir {sp_hing} mila kar 1 minute dheemi aanch par pakayein.")
    elif aromatics:
        en_steps.append(f"Add {arom_en} and sauté over medium heat for 3 to 4 minutes until golden and fragrant.")
        hi_steps.append(f"अब {arom_hi} डालकर मध्यम आंच पर 3 से 4 मिनट तक सुनहरा होने तक भूनें।")
        hing_steps.append(f"Ab {arom_hing} daal kar medium aanch par 3 se 4 minute sunehra hone tak bhoonein.")
    elif spices:
        if only_salt:
            en_steps.append(f"Season with {sp_en} and mix thoroughly.")
            hi_steps.append(f"स्वाद के लिए {sp_hi} डालकर अच्छे से मिलाएं।")
            hing_steps.append(f"Swaad ke liye {sp_hing} daal kar acche se milayein.")
        else:
            en_steps.append(f"Stir in {sp_en} over low heat for 30 seconds so the spices release their aroma without burning.")
            hi_steps.append(f"धीमी आंच पर {sp_hi} डालकर 30 सेकंड भूनें ताकि मसालों की खुशबू अच्छी तरह आ जाए।")
            hing_steps.append(f"Dheemi aanch par {sp_hing} daal kar 30 second bhoonein taaki masale jalein nahi aur khushboo aa jaye.")

    if mains or liquids:
        m_en = _fmt_list(_fmt_ing_group(mains, "English"))
        m_hi = _fmt_list(_fmt_ing_group(mains, "Hindi"), "और")
        m_hing = _fmt_list(_fmt_ing_group(mains, "Hinglish"), "aur")

        liq_en = _fmt_list(_fmt_ing_group(liquids, "English"))
        liq_hi = _fmt_list(_fmt_ing_group(liquids, "Hindi"), "और")
        liq_hing = _fmt_list(_fmt_ing_group(liquids, "Hinglish"), "aur")

        if mains and liquids:
            if ctx["uses_cooker"]:
                en_steps.append(f"Add {m_en} along with {liq_en}, stir well, and pressure cook for 3 to 4 whistles until tender.")
                hi_steps.append(f"अब {m_hi} और {liq_hi} डालकर अच्छे से मिलाएं और 3 से 4 सीटी आने तक पकाएं।")
                hing_steps.append(f"Ab {m_hing} aur {liq_hing} daal kar acche se milayein aur 3 se 4 seeti aane tak pakayein.")
            else:
                en_steps.append(f"Mix in {m_en} and {liq_en}, cover, and cook over low heat for 6 to 8 minutes until thoroughly cooked.")
                hi_steps.append(f"अब {m_hi} और {liq_hi} मिलाकर ढक दें और धीमी आंच पर 6 से 8 मिनट तक अच्छी तरह पकने दें।")
                hing_steps.append(f"Ab {m_hing} aur {liq_hing} mila kar dhak dein aur dheemi aanch par 6 se 8 minute acche se pakne dein.")
        elif mains:
            if ctx["uses_tawa"]:
                en_steps.append(f"Prepare the {m_en} mixture evenly and cook on {vessel['English']} for 2 to 3 minutes per side until golden and crisp.")
                hi_steps.append(f"{m_hi} को तैयार करके {vessel['Hindi']} पर दोनों तरफ से 2 से 3 मिनट तक सुनहरा और कुरकुरा सेंक लें।")
                hing_steps.append(f"{m_hing} ko tayyar karke {vessel['Hinglish'].lower()} par dono taraf se 2 se 3 minute sunehra aur crispy senk lein.")
            else:
                en_steps.append(f"Add {m_en}, toss gently to coat with the seasoning, cover, and cook over low heat for 5 to 7 minutes.")
                hi_steps.append(f"अब {m_hi} डालकर मसाले में अच्छी तरह मिलाएं, ढक दें और धीमी आंच पर 5 से 7 मिनट तक पकाएं।")
                hing_steps.append(f"Ab {m_hing} daal kar masale mein acche se milayein, dhak dein aur dheemi aanch par 5 se 7 minute pakayein.")
        elif liquids:
            en_steps.append(f"Pour in {liq_en} and simmer for 5 minutes until well blended.")
            hi_steps.append(f"अब {liq_hi} डालकर 5 मिनट तक धीमी आंच पर उबालें।")
            hing_steps.append(f"Ab {liq_hing} daal kar 5 minute dheemi aanch par ubaalein.")

    if garnishes or sweets:
        fin_items = garnishes + sweets
        g_en = _fmt_list(_fmt_ing_group(fin_items, "English"))
        g_hi = _fmt_list(_fmt_ing_group(fin_items, "Hindi"), "और")
        g_hing = _fmt_list(_fmt_ing_group(fin_items, "Hinglish"), "aur")
        en_steps.append(f"Garnish with {g_en}, mix gently, and serve the {dish_name} hot.")
        hi_steps.append(f"ऊपर से {g_hi} डालकर हल्के हाथ से मिलाएं और गरमा-गरम {dish_name} परोसें।")
        hing_steps.append(f"Upar se {g_hing} daal kar halke haath se milayein aur garma-garam {dish_name} paros dein.")
    else:
        en_steps.append(f"Taste and adjust seasoning if needed, then serve the {dish_name} hot.")
        hi_steps.append(f"स्वाद चेक करें और गरमा-गरम {dish_name} परोसें।")
        hing_steps.append(f"Taste check karein aur garma-garam {dish_name} paros dein.")

    if len(en_steps) <= 1:
        en_steps = [
            f"Measure and prepare all base ingredients for {dish_name} ({servings} servings).",
            f"Heat oil or ghee in {vessel['English']} over medium heat and sauté aromatics and spices until fragrant.",
            f"Add the main ingredients for {dish_name}, mix well, and cook covered over low heat until done.",
            f"Adjust salt to taste, garnish with fresh coriander, and serve {dish_name} hot.",
        ]
        hi_steps = [
            f"{dish_name} ({servings} लोगों के लिए) की सभी सामग्री सटीक मात्रा में तैयार कर लें।",
            f"{vessel['Hindi']} में मध्यम आंच पर तेल या घी गरम करें और तड़का व मसाले खुशबू आने तक भूनें।",
            f"अब {dish_name} की मुख्य सामग्री डालकर अच्छे से मिलाएं और धीमी आंच पर ढककर पकाएं।",
            f"स्वादानुसार नमक मिलाएं, हरे धनिए से सजाएं और गरमा-गरम {dish_name} परोसें।",
        ]
        hing_steps = [
            f"{dish_name} ({servings} logon ke liye) ki saari samagri exact quantities mein tayyar kar lein.",
            f"{vessel['Hinglish']} mein medium aanch par tel ya ghee garam karein aur tadka aur masale khushboo aane tak bhoonein.",
            f"Ab {dish_name} ki main samagri daal kar acche se milayein aur dheemi aanch par dhak kar pakayein.",
            f"Swaad anusar namak milayein, hare dhaniye se garnish karein aur garma-garam {dish_name} paros dein.",
        ]

    return {
        "English": [_capitalize_first(s) for s in en_steps],
        "Hindi": hi_steps,
        "Hinglish": [_capitalize_first(s) for s in hing_steps],
    }


def _clean_for_voice(text, language="Hinglish"):
    """Written text ko natural bolne layak banao ('g' -> 'grams', symbols remove)."""
    v = re.sub(r"<[^>]+>", " ", str(text or ""))
    v = re.sub(r"[*`#🍲⚖️🔥💪⏱️•→\-]+", " ", v)
    if language == "Hindi":
        v = re.sub(r"\b(\d+(?:\.\d+)?)\s*g\b", r"\1 ग्राम", v)
        v = re.sub(r"\b(\d+(?:\.\d+)?)\s*ml\b", r"\1 मिलीलीटर", v)
        v = v.replace("tsp", "छोटा चम्मच").replace("kcal", "कैलोरी")
    elif language == "English":
        v = re.sub(r"\b(\d+(?:\.\d+)?)\s*g\b", r"\1 grams", v)
        v = re.sub(r"\b(\d+(?:\.\d+)?)\s*ml\b", r"\1 milliliters", v)
        v = v.replace("tsp", "teaspoon").replace("kcal", "calories")
    else:
        v = re.sub(r"\b(\d+(?:\.\d+)?)\s*g\b", r"\1 gram", v)
        v = re.sub(r"\b(\d+(?:\.\d+)?)\s*ml\b", r"\1 ml", v)
        v = v.replace("tsp", "chhota chammach").replace("kcal", "calories")
    return re.sub(r"\s+", " ", v).strip()


def generate_3lang_recipe_scripts(raw_text, dish_name, conversions, servings=1, matched_items=None):
    """Teeno languages me clean, numbered written scripts (PDF/TXT/HTML safe), voice scripts, aur steps banayega."""
    if matched_items is None:
        matched_items = []
        for row in conversions:
            ing_obj = match_ingredient_info(row["andaaz"])
            if ing_obj:
                matched_items.append({
                    "id": ing_obj["id"],
                    "names": ing_obj["names"],
                    "grams": row["grams"],
                    "role": ing_obj["role"],
                })
            else:
                matched_items.append({
                    "id": "custom",
                    "names": row.get("_names") or {"English": row["andaaz"], "Hindi": row["andaaz"], "Hinglish": row["andaaz"]},
                    "grams": row["grams"],
                    "role": row.get("_role", "main"),
                })

    steps_3lang = _build_structured_steps(dish_name, matched_items, raw_text, servings=servings)

    def _format_plain_steps(step_list):
        return "\n".join(f"{i}. {s}" for i, s in enumerate(step_list, 1))

    written_scripts = {
        "English": _format_plain_steps(steps_3lang["English"]),
        "Hindi": _format_plain_steps(steps_3lang["Hindi"]),
        "Hinglish": _format_plain_steps(steps_3lang["Hinglish"]),
    }

    ing_lines = {"Hindi": [], "English": [], "Hinglish": []}
    for it in matched_items:
        ing_lines["English"].append(f"{it['grams']} {it['names']['English']}")
        ing_lines["Hindi"].append(f"{_grams_for_lang(it['grams'], 'Hindi')} {it['names']['Hindi']}")
        ing_lines["Hinglish"].append(f"{it['grams']} {it['names']['Hinglish']}")

    voice_scripts = {
        "English": _clean_for_voice(
            f"{dish_name} recipe for {servings} servings. "
            f"Ingredients: {', '.join(ing_lines['English'])}. "
            f"Method: {' '.join(steps_3lang['English'])}",
            language="English",
        ),
        "Hindi": _clean_for_voice(
            f"{dish_name} की रेसिपी, {servings} लोगों के लिए। "
            f"सटीक सामग्री: {', '.join(ing_lines['Hindi'])}। "
            f"बनाने की विधि: {' '.join(steps_3lang['Hindi'])}",
            language="Hindi",
        ),
        "Hinglish": _clean_for_voice(
            f"{dish_name} ki recipe, {servings} logon ke liye. "
            f"Exact samagri: {', '.join(ing_lines['Hinglish'])}. "
            f"Banane ka tarika: {' '.join(steps_3lang['Hinglish'])}",
            language="Hinglish",
        ),
    }

    return written_scripts, voice_scripts, steps_3lang


# ==========================================
# 6. MAIN UNIVERSAL ENGINE (HAR DISH KE LIYE)
# ==========================================
def match_ingredient_info(text):
    """Exact word-boundary ke saath INGREDIENT_DB entry dhoondo (dal verb-safe)."""
    lowered = (text or "").lower()
    for item in INGREDIENT_DB:
        if any(_has_word(lowered, kw, ing_id=item["id"]) for kw in item["keywords"]):
            return item
    return None


def _extract_quantity_before(context_before, ing, language="Hinglish"):
    """
    Sirf ingredient ke theek pehle wale clause me likhi quantity padhega
    (comma ya 'aur'/'and' ke peeche wali doosre ingredient ki quantity bleed nahi hogi).
    """
    clause = _CLAUSE_SPLIT_RE.split(context_before)[-1]
    ctx = clause.translate(DEVANAGARI_DIGITS).lower().strip()
    if not ctx:
        return round(float(ing["base_grams"]), 1), None

    lbl = {
        "thoda": {"English": "a little (1/2 tsp)", "Hindi": "थोड़ा सा (1/2 चम्मच)", "Hinglish": "thoda sa (1/2 tsp)"},
        "chutki": {"English": "1 pinch", "Hindi": "1 चुटकी", "Hinglish": "1 chutki"},
        "swad": {"English": "to taste (1 tsp)", "Hindi": "स्वादानुसार (1 चम्मच)", "Hinglish": "swad anusar (1 tsp)"},
        "kg": {"English": "kg", "Hindi": "किलो", "Hinglish": "kg"},
        "gram": {"English": "g", "Hindi": "ग्राम", "Hinglish": "g"},
        "liter": {"English": "L", "Hindi": "लीटर", "Hinglish": "L"},
        "katori": {"English": "bowl", "Hindi": "कटोरी", "Hinglish": "katori"},
        "mutthi": {"English": "handful", "Hindi": "मुट्ठी", "Hinglish": "mutthi"},
        "chammach": {"English": "tsp", "Hindi": "चम्मच", "Hinglish": "chammach"},
        "cup": {"English": "cup", "Hindi": "कप", "Hinglish": "cup"},
        "glass": {"English": "glass", "Hindi": "गिलास", "Hinglish": "glass"},
    }
    lang = language if language in ("English", "Hindi", "Hinglish") else "Hinglish"

    mult = 1.0
    has_explicit_num = False
    nums = re.findall(r"(\d+(?:\.\d+)?)", ctx)
    if nums:
        val = float(nums[-1])
        if 0.1 <= val <= 1000:
            mult = val
            has_explicit_num = True
    else:
        for word, val in WORD_TO_NUM.items():
            for m_w in re.finditer(rf"{_WB_L}{re.escape(word)}{_WB_R}", ctx):
                if word == "do":
                    prev_words = ctx[:m_w.start()].strip().split()
                    if prev_words and prev_words[-1] in _DO_VERB_PRECEDERS:
                        continue
                mult = val
                has_explicit_num = True
                break
            if has_explicit_num:
                break

    # 1. Explicit metric units first
    if re.search(rf"{_WB_L}(?:किलो|किलोग्राम|kg|kilo|kilogram){_WB_R}", ctx):
        return round(1000.0 * mult, 1), f"{_fmt_num(mult)} {lbl['kg'][lang]}"
    if re.search(rf"{_WB_L}(?:पाव|paav){_WB_R}", ctx):
        return round(250.0 * mult, 1), f"{_fmt_num(mult)} pav"
    if re.search(rf"{_WB_L}(?:ग्राम|gm|gms|gram|grams){_WB_R}", ctx):
        return round(mult, 1), f"{_fmt_num(mult)} {lbl['gram'][lang]}"
    if re.search(rf"{_WB_L}(?:लीटर|लिटर|ltr|liter|litre){_WB_R}", ctx):
        return round(1000.0 * mult, 1), f"{_fmt_num(mult)} {lbl['liter'][lang]}"

    # 2. Specific container units BEFORE vague 'thoda'
    if re.search(rf"{_WB_L}(?:katori|bowl|bowls|कटोरी){_WB_R}", ctx):
        return round(80.0 * mult, 1), f"{_fmt_num(mult)} {lbl['katori'][lang]}"
    if re.search(rf"{_WB_L}(?:mutthi|handful|मुट्ठी){_WB_R}", ctx):
        return round(15.0 * mult, 1), f"{_fmt_num(mult)} {lbl['mutthi'][lang]}"
    if re.search(rf"{_WB_L}(?:chammach|chamach|spoon|spoons|tsp|tbsp|चम्मच){_WB_R}", ctx):
        return round(5.0 * mult, 1), f"{_fmt_num(mult)} {lbl['chammach'][lang]}"
    if re.search(rf"{_WB_L}(?:cup|cups|कप){_WB_R}", ctx):
        return round(120.0 * mult, 1), f"{_fmt_num(mult)} {lbl['cup'][lang]}"
    if re.search(rf"{_WB_L}(?:glass|गिलास){_WB_R}", ctx):
        return round(250.0 * mult, 1), f"{_fmt_num(mult)} {lbl['glass'][lang]}"

    # 3. Traditional vague andaaz phrases (within same clause only)
    if re.search(rf"{_WB_L}(?:chutki|pinch|चुटकी){_WB_R}", ctx):
        return 1.0, lbl["chutki"][lang]
    if re.search(rf"{_WB_L}(?:swad|taste|स्वाद){_WB_R}", ctx):
        return 5.0, lbl["swad"][lang]
    if re.search(rf"{_WB_L}(?:thoda|thodi|thode|little|थोड़ा|थोड़ी|थोड़े){_WB_R}", ctx):
        g_val = float(ing["base_grams"]) if ing["role"] in ("fat", "liquid") else 2.5
        return g_val, lbl["thoda"][lang]

    # 4. Bare count (e.g. "2 aloo", "2 pyaz")
    if has_explicit_num:
        return round(ing["base_grams"] * mult, 1), f"{_fmt_num(mult)}"

    return round(ing["base_grams"] * mult, 1), None


def build_dynamic_recipe(transcript_text, dish="Home Recipe", language="Hinglish", servings=1, fallback_fn=None):
    """
    UNIVERSAL MASTER ENGINE (Grammar-Perfect & Clause-Isolated):
    - 60+ DB ingredients + Unknown-Ingredient Auto-Catcher
    - Clause-isolated quantity extraction (zero quantity bleeding across commas)
    - Fixed 'daal do' -> Dal & 'do' -> 2x false positives
    - Clean, grammatically accurate 3-language structured steps & voice scripts
    - Live servings scaling (grams, calories, protein, approx Rs prices)
    """
    text = (transcript_text or "").strip()
    lowered = text.lower()
    detected_dish = detect_dish_from_text(text, fallback_dish=dish)

    conversions = []
    matched_items = []
    grocery_items = []
    matched_keywords = set()
    total_calories = 0
    total_protein = 0.0

    if text:
        for ing in INGREDIENT_DB:
            all_positions = []
            for kw in ing["keywords"]:
                all_positions.extend(_find_keyword_positions(lowered, kw, ing_id=ing["id"]))

            if not all_positions:
                continue

            all_positions.sort()
            matched_keywords.update(ing["keywords"])

            chosen_base_g = None
            chosen_phrase = None
            for pos in all_positions:
                before_ctx = text[max(0, pos - 34):pos]
                cand_g, cand_phrase = _extract_quantity_before(before_ctx, ing, language=language)
                if cand_phrase is not None:
                    chosen_base_g = cand_g
                    chosen_phrase = cand_phrase
                    break

            if chosen_base_g is None:
                chosen_base_g = float(ing["base_grams"])

            scaled_g = round(chosen_base_g * servings, 1)
            cals = round((scaled_g / 100.0) * ing["cal_per_100"])
            prot = (scaled_g / 100.0) * ing["protein_per_100"]

            ing_name = ing["names"].get(language, ing["names"]["Hinglish"])
            andaaz_label = f"{chosen_phrase} {ing_name}" if chosen_phrase else ing_name
            grams_str = f"{_fmt_num(scaled_g)} {ing['unit']}"

            conversions.append({
                "andaaz": andaaz_label,
                "grams": grams_str,
                "calories": int(cals),
            })
            matched_items.append({
                "id": ing["id"],
                "names": ing["names"],
                "grams": grams_str,
                "role": ing["role"],
                "first_pos": all_positions[0],
            })

            if not ing.get("skip_grocery"):
                est_price = max(ing["min_price"], round((scaled_g / 100.0) * ing["price_per_100"]))
                grocery_items.append({
                    "Item": ing_name,
                    "Quantity": grams_str,
                    "Price": int(est_price),
                    "Store": ing["store"].get(language, ing["store"]["Hinglish"]),
                    "pantry_basic": ing.get("pantry_basic", False),
                })

            total_calories += cals
            total_protein += prot

        extra_conv, extra_groc = _catch_unknown_ingredients(text, matched_keywords, servings=servings)
        for ec in extra_conv:
            matched_items.append({
                "id": "custom",
                "names": ec.pop("_names"),
                "grams": ec["grams"],
                "role": ec.pop("_role"),
                "first_pos": 999999,
            })
        conversions.extend(extra_conv)
        grocery_items.extend(extra_groc)
        total_calories += sum(c["calories"] for c in extra_conv)

    matched_items.sort(key=lambda x: x.get("first_pos", 999999))

    if not conversions and fallback_fn is not None and not text:
        fb = fallback_fn(text, dish=detected_dish)
        conversions = fb.get("conversions", [])
        total_calories = fb.get("total_calories", 0)
        cook_time = fb.get("cook_time", "15 mins")
        protein_str = fb.get("protein", "0 g")
    else:
        cook_mins = min(45, max(10, 10 + len(conversions) * 3))
        if detected_dish in ("Gajar Halwa", "Rice Kheer", "Rajma Chawal", "Chole Masala"):
            cook_mins = 35
        cook_time = f"{cook_mins} mins"
        protein_str = f"{round(total_protein, 1)} g"

    scripts_3lang, voice_scripts_3lang, steps_3lang = generate_3lang_recipe_scripts(
        raw_text=text,
        dish_name=detected_dish,
        conversions=conversions,
        servings=servings,
        matched_items=matched_items if matched_items else None,
    )

    return {
        "detected_dish": detected_dish,
        "total_calories": int(total_calories),
        "protein": protein_str,
        "cook_time": cook_time,
        "conversions": conversions,
        "grocery_items": grocery_items,
        "scripts_3lang": scripts_3lang,
        "voice_scripts_3lang": voice_scripts_3lang,
        "steps_3lang": steps_3lang,
        "is_dynamic": bool(conversions),
    }