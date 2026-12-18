import re

def scale_text_numbers(text, servings):
    """String ke andar ke numbers (jaise '50 g', '12 g') ko servings se multiply karega."""
    if not text or servings == 1:
        return str(text)

    def multiply_match(match):
        num = float(match.group(0)) * servings
        # Agar whole number aaye to decimal hata do (jaise 100.0 -> 100)
        return str(int(num)) if num.is_integer() else str(round(num, 1))

    return re.sub(r"\d+(?:\.\d+)?", multiply_match, str(text))


def scale_recipe_data(bedrock_result, servings):
    """Grams, calories aur protein ko servings ke hisaab se multiply karega."""
    scaled_conversions = []
    for row in bedrock_result.get("conversions", []):
        scaled_conversions.append({
            "andaaz": row["andaaz"],
            "grams": scale_text_numbers(row["grams"], servings),
            "calories": round(float(row["calories"]) * servings),
        })

    return {
        "total_calories": round(float(bedrock_result.get("total_calories", 0)) * servings),
        "protein": scale_text_numbers(bedrock_result.get("protein", "0 g"), servings),
        "cook_time": bedrock_result.get("cook_time", "15 mins"),
        "conversions": scaled_conversions,
    }


def scale_grocery_plan(grocery_plan, servings):
    """Hostel grocery ki quantity, item price aur total budget multiply karega."""
    scaled_items = []
    total_budget = 0

    for row in grocery_plan.get("items", []):
        new_price = round(float(row["Price"]) * servings)
        total_budget += new_price
        scaled_items.append({
            "Item": row["Item"],
            "Quantity": scale_text_numbers(row["Quantity"], servings),
            "Price": new_price,
            "Store": row["Store"],
        })

    # Blinkit/Zepto copy list bhi nayi quantity aur price ke saath banao
    copy_lines = [f"- {item['Item']} ({item['Quantity']}) - Rs {item['Price']}" for item in scaled_items]
    copy_lines.append(f"Total ({servings} servings): Rs {total_budget}")

    return {
        "items": scaled_items,
        "total_budget": total_budget,
        "hack": grocery_plan.get("hack", ""),
        "copy_text": "\n".join(copy_lines),
    }