# =========================================================
# ANDAAZ SE - PHASE 6 MODULE
# File: utils/grocery.py
# Kaam: Hostel Mode Smart Grocery List, Total Budget & Hostel Hacks
# =========================================================

GROCERY_DATA = {
    "Poha": {
        "items": [
            {"Item": "Poha", "Quantity": "200g", "Price": 25, "Store": "Blinkit / Local Kirana"},
            {"Item": "Pyaz", "Quantity": "2 pcs", "Price": 15, "Store": "Zepto / Local Kirana"},
            {"Item": "Haldi", "Quantity": "50g", "Price": 20, "Store": "Instamart"},
            {"Item": "Rai", "Quantity": "50g", "Price": 18, "Store": "Blinkit"},
        ],
        "hacks": {
            "Hinglish": "Kadhai nahi hai? Hostel wali steel plate ya electric kettle me banao! Pyaaz kaatne ka time nahi toh Rs 10 ka sev-namkeen daal do.",
            "Hindi": "कड़ाही नहीं है? हॉस्टल की स्टील प्लेट या इलेक्ट्रिक केटल में बनाएं! प्याज़ काटने का समय न हो तो ₹10 का सेव-नमकीन डालें।",
            "English": "No kadhai? Make it in a hostel steel plate or electric kettle! Short on time? Top with a Rs 10 sev-namkeen pack."
        }
    },
    "Gajar Halwa": {
        "items": [
            {"Item": "Gajar", "Quantity": "500g", "Price": 30, "Store": "Blinkit / Local Kirana"},
            {"Item": "Doodh", "Quantity": "500ml", "Price": 28, "Store": "Zepto / Local Kirana"},
            {"Item": "Cheeni", "Quantity": "100g", "Price": 10, "Store": "Local Kirana"},
            {"Item": "Ghee", "Quantity": "50g", "Price": 45, "Store": "Instamart"},
        ],
        "hacks": {
            "Hinglish": "Ghee nahi hai? Butter use karo - Rs 20 bachega! Doodh nahi hai? Amul Taaza tetra pack use karo.",
            "Hindi": "घी नहीं है? बटर इस्तेमाल करें - ₹20 बचेंगे! दूध नहीं है? अमूल ताज़ा टेट्रा पैक उपयोग करें।",
            "English": "No ghee? Use butter to save Rs 20! No fresh milk? Use an Amul Taaza tetra pack."
        }
    },
    "Rajma Chawal": {
        "items": [
            {"Item": "Rajma", "Quantity": "250g", "Price": 45, "Store": "Blinkit"},
            {"Item": "Chawal", "Quantity": "500g", "Price": 40, "Store": "Local Kirana"},
            {"Item": "Pyaz", "Quantity": "2 pcs", "Price": 15, "Store": "Zepto"},
            {"Item": "Tomato", "Quantity": "2 pcs", "Price": 15, "Store": "Instamart"},
        ],
        "hacks": {
            "Hinglish": "Pressure cooker nahi hai? Blinkit/Zepto se ready boiled rajma pack mangwao — 10 min me induction par ready!",
            "Hindi": "प्रेशर कुकर नहीं है? Blinkit/Zepto से उबला हुआ राजमा पैक मंगवाएं — 10 मिनट में इंडक्शन पर तैयार!",
            "English": "No pressure cooker? Grab a ready-boiled rajma pouch on Blinkit/Zepto — ready on induction in 10 mins!"
        }
    },
    "Kadhai Paneer": {
        "items": [
            {"Item": "Paneer", "Quantity": "200g", "Price": 80, "Store": "Zepto"},
            {"Item": "Shimla Mirch", "Quantity": "2 pcs", "Price": 20, "Store": "Blinkit"},
            {"Item": "Tomato", "Quantity": "2 pcs", "Price": 15, "Store": "Local Kirana"},
            {"Item": "Masala", "Quantity": "1 pack", "Price": 25, "Store": "Instamart"},
        ],
        "hacks": {
            "Hinglish": "Ghee/Cream nahi hai? Butter ya 2 chammach doodh ki malai use karo — Rs 20 bachega aur dhaba taste aayega!",
            "Hindi": "घी/क्रीम नहीं है? बटर या 2 चम्मच दूध की मलाई डालें — ₹20 बचेंगे और ढाबे जैसा स्वाद आएगा!",
            "English": "No ghee or cream? Use butter or 2 spoons of milk malai — saves Rs 20 with rich dhaba taste!"
        }
    },
    "Custom": {
        "items": [
            {"Item": "Basic Masale", "Quantity": "1 pack", "Price": 50, "Store": "Local Kirana"},
            {"Item": "Oil", "Quantity": "200ml", "Price": 30, "Store": "Blinkit / Zepto"},
            {"Item": "Pyaz", "Quantity": "2 pcs", "Price": 15, "Store": "Instamart"},
        ],
        "hacks": {
            "Hinglish": "Ghee nahi hai? Butter use karo - Rs 20 bachega! Doodh nahi hai? Amul Taaza use karo! Kadhai nahi hai? Hostel wali steel plate me banao.",
            "Hindi": "घी नहीं है? बटर इस्तेमाल करें - ₹20 बचेंगे! दूध नहीं है? अमूल ताज़ा लें! कड़ाही नहीं है? हॉस्टल की स्टील प्लेट में बनाएं।",
            "English": "No ghee? Use butter to save Rs 20! No milk? Use Amul Taaza! No kadhai? Cook in a hostel steel plate."
        }
    }
}


def get_grocery_plan(dish_name, language="Hinglish"):
    """Selected dish ke liye Hostel Mode grocery list, total budget aur hacks return karta hai."""
    data = GROCERY_DATA.get(dish_name, GROCERY_DATA["Custom"])
    items = data["items"]
    total_budget = sum(item["Price"] for item in items)
    hack = data["hacks"].get(language, data["hacks"]["Hinglish"])

    # Blinkit / Zepto mein copy-paste karne ke liye clean text list
    lines = [f"ANDAAZ SE Hostel Shopping List ({dish_name}):"]
    for row in items:
        lines.append(f"- {row['Item']} ({row['Quantity']}) - Rs {row['Price']}")
    lines.append(f"Total Budget: Rs {total_budget}")

    return {
        "dish": dish_name,
        "items": items,
        "total_budget": total_budget,
        "hack": hack,
        "copy_text": "\n".join(lines),
    }