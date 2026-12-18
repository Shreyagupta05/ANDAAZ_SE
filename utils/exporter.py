# FIX 6: Instant Recipe Book Export (Voice hi-IN/en-IN + .txt + Designer PDF + WhatsApp Share)
    render_recipe_export_section(
        dish_name=active_dish,
        servings=servings,
        mode=current_mode,
        calories=bedrock_result["total_calories"],
        protein=bedrock_result["protein"],
        cook_time=bedrock_result["cook_time"],
        conversions=bedrock_result["conversions"],
        en_inst=en_instructions,
        hi_inst=hi_instructions,
        hing_inst=hing_instructions,
        voice_hi=voice_hi,
        voice_en=voice_en,
        language=language,
        is_master_recipe=bool(master_text),
        user=st.session_state.get("current_user"),
    )