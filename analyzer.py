"""
AEO Diagnostic — Response Analyzer
Analyzes AI responses to measure brand visibility, competitor presence,
and generates actionable recommendations for the seller.
"""

import re


def analyze_single_response(response_text: str, brand_name: str, competitors: list) -> dict:
    """
    Analyze a single AI engine's response for brand visibility.
    
    Scoring (0-100):
    - Brand mentioned at all: +25 pts
    - Position bonus (earlier = better): up to +25 pts
    - Frequency bonus (multiple mentions): up to +15 pts
    - First brand mentioned among competitors: +15 pts
    - Positive sentiment near brand: up to +10 pts
    - Brand in conclusion/final pick: +10 pts
    """
    if not response_text:
        return _empty_result(brand_name, competitors)
    
    # Strip reasoning model tags (e.g. <think>...</think>) from response
    cleaned = re.sub(r'<think>.*?</think>', '', response_text, flags=re.DOTALL).strip()
    if cleaned:
        response_text = cleaned
    
    text_lower = response_text.lower()
    brand_lower = brand_name.lower().strip()
    
    score = 0
    brand_mentioned = brand_lower in text_lower
    mention_count = text_lower.count(brand_lower) if brand_mentioned else 0
    brand_position = -1
    position_label = "Not Mentioned"
    
    # --- Score Calculation ---
    
    if brand_mentioned:
        brand_position = text_lower.index(brand_lower)
        total_length = len(text_lower)
        
        # 1. Brand mentioned at all (+25)
        score += 25
        
        # 2. Position bonus — earlier mention = higher score (up to +25)
        relative_pos = brand_position / total_length
        if relative_pos < 0.10:
            score += 25
            position_label = "🏆 Top Pick"
        elif relative_pos < 0.25:
            score += 20
            position_label = "🥈 Top 3"
        elif relative_pos < 0.40:
            score += 14
            position_label = "🥉 Top 5"
        elif relative_pos < 0.60:
            score += 8
            position_label = "📋 Middle"
        else:
            score += 3
            position_label = "⬇️ Bottom"
        
        # 3. Frequency bonus (up to +15)
        score += min(15, mention_count * 5)
        
        # 4. First brand among competitors? (+15)
        competitors_before = 0
        for comp in competitors:
            comp_lower = comp.lower().strip()
            if comp_lower and comp_lower in text_lower:
                comp_pos = text_lower.index(comp_lower)
                if comp_pos < brand_position:
                    competitors_before += 1
        
        if competitors_before == 0:
            score += 15  # Brand mentioned before all competitors
        
        # 5. Positive sentiment near brand (+10)
        positive_words = [
            'recommend', 'best', 'excellent', 'top', 'great', 'popular',
            'trusted', 'leading', 'premium', 'high-quality', 'favorite',
            'outstanding', 'superior', 'ideal', 'perfect', 'winner',
            'top pick', 'best overall', 'editor', 'choice', 'highly rated'
        ]
        context_start = max(0, brand_position - 300)
        context_end = min(len(text_lower), brand_position + len(brand_lower) + 300)
        brand_context = text_lower[context_start:context_end]
        
        positive_hits = sum(1 for word in positive_words if word in brand_context)
        score += min(10, positive_hits * 3)
        
        # 6. Brand in conclusion/final section (+10)
        last_quarter = text_lower[int(total_length * 0.75):]
        if brand_lower in last_quarter:
            conclusion_words = ['overall', 'conclusion', 'final', 'recommend', 'best', 'winner', 'pick']
            if any(w in last_quarter for w in conclusion_words):
                score += 10
    
    # --- Competitor Analysis ---
    competitor_data = {}
    for comp in competitors:
        comp_clean = comp.strip()
        comp_lower = comp_clean.lower()
        if not comp_lower:
            continue
        
        comp_mentioned = comp_lower in text_lower
        comp_count = text_lower.count(comp_lower) if comp_mentioned else 0
        comp_pos = text_lower.index(comp_lower) if comp_mentioned else -1
        
        competitor_data[comp_clean] = {
            "mentioned": comp_mentioned,
            "count": comp_count,
            "position": comp_pos,
            "mentioned_before_brand": comp_pos < brand_position if (comp_mentioned and brand_mentioned) else False
        }
    
    # --- Extract brand context snippet ---
    snippet = ""
    if brand_mentioned:
        start = max(0, brand_position - 100)
        end = min(len(response_text), brand_position + len(brand_name) + 200)
        snippet = "..." + response_text[start:end].strip() + "..."
    
    return {
        "score": min(100, max(0, score)),
        "brand_mentioned": brand_mentioned,
        "mention_count": mention_count,
        "position_label": position_label,
        "brand_position": brand_position,
        "competitor_data": competitor_data,
        "snippet": snippet,
        "response_length": len(response_text)
    }


def _empty_result(brand_name: str, competitors: list) -> dict:
    """Return an empty result when the AI didn't respond."""
    return {
        "score": 0,
        "brand_mentioned": False,
        "mention_count": 0,
        "position_label": "❌ No Response",
        "brand_position": -1,
        "competitor_data": {c.strip(): {"mentioned": False, "count": 0, "position": -1, "mentioned_before_brand": False} for c in competitors if c.strip()},
        "snippet": "",
        "response_length": 0
    }


def analyze_all_responses(engine_results: list, brand_name: str, competitors: list) -> dict:
    """
    Analyze responses from all AI engines.
    Returns overall analysis with per-engine breakdowns.
    """
    analyses = []
    
    for result in engine_results:
        response_text = result.get("response", "")
        analysis = analyze_single_response(response_text, brand_name, competitors)
        analysis["engine"] = result.get("engine", "Unknown")
        analysis["model"] = result.get("model", "Unknown")
        analysis["icon"] = result.get("icon", "⚪")
        analysis["success"] = result.get("success", False)
        analysis["error"] = result.get("error", None)
        analysis["raw_response"] = response_text
        analyses.append(analysis)
    
    # Calculate overall AEO score (weighted average)
    successful = [a for a in analyses if a["success"]]
    if successful:
        overall_score = round(sum(a["score"] for a in successful) / len(successful))
    else:
        overall_score = 0
    
    # Count how many engines mention the brand
    engines_mentioning = sum(1 for a in analyses if a["brand_mentioned"])
    
    # Overall grade
    if overall_score >= 80:
        grade = "A"
        grade_color = "#00FF88"
        grade_label = "Excellent AI Visibility"
    elif overall_score >= 60:
        grade = "B"
        grade_color = "#88FF00"
        grade_label = "Good AI Visibility"
    elif overall_score >= 40:
        grade = "C"
        grade_color = "#FFD700"
        grade_label = "Moderate — Room for Improvement"
    elif overall_score >= 20:
        grade = "D"
        grade_color = "#FF8800"
        grade_label = "Poor — Needs Attention"
    else:
        grade = "F"
        grade_color = "#FF4444"
        grade_label = "Critical — Not Visible to AI"
    
    return {
        "overall_score": overall_score,
        "grade": grade,
        "grade_color": grade_color,
        "grade_label": grade_label,
        "engines_mentioning": engines_mentioning,
        "total_engines": len(analyses),
        "per_engine": analyses
    }


def generate_recommendations(analysis: dict, brand_name: str) -> list:
    """Generate actionable recommendations based on the analysis."""
    recommendations = []
    overall = analysis["overall_score"]
    engines = analysis["per_engine"]
    
    # Check which engines DON'T mention the brand
    missing_engines = [e for e in engines if e["success"] and not e["brand_mentioned"]]
    mentioning_engines = [e for e in engines if e["success"] and e["brand_mentioned"]]
    
    if missing_engines:
        engine_names = ", ".join(e["engine"] for e in missing_engines)
        recommendations.append({
            "priority": "🔴 Critical",
            "title": f"Not Visible on {engine_names}",
            "detail": f"\"{brand_name}\" is not mentioned at all by {engine_names}. These AI engines don't know about your product or don't consider it relevant for this query. Focus on building online presence, getting reviews, and creating content that AI can reference."
        })
    
    # Check position
    low_position = [e for e in mentioning_engines if e["score"] < 40]
    if low_position:
        engine_names = ", ".join(e["engine"] for e in low_position)
        recommendations.append({
            "priority": "🟡 Important",
            "title": f"Low Ranking on {engine_names}",
            "detail": f"Your brand is mentioned but ranked low. AI engines list other brands before yours. Improve your product descriptions with specific use-case language, unique differentiators, and clear benefit statements."
        })
    
    # Competitor dominance
    for engine in engines:
        if engine["success"]:
            dominant_comps = [
                name for name, data in engine["competitor_data"].items()
                if data["mentioned_before_brand"] and data["count"] > 1
            ]
            if dominant_comps:
                recommendations.append({
                    "priority": "🟡 Important",
                    "title": f"Competitors Outranking You on {engine['engine']}",
                    "detail": f"Brands like {', '.join(dominant_comps[:3])} are mentioned before your brand. Study their product descriptions, review profiles, and content strategy to understand what makes AI favor them."
                })
                break  # Only add this recommendation once
    
    # General recommendations based on score
    if overall < 60:
        recommendations.append({
            "priority": "💡 Strategy",
            "title": "Improve Product Content for AI Readability",
            "detail": "AI engines pull from structured product data. Ensure your Amazon listing has: (1) Clear, benefit-driven bullet points, (2) Detailed A+ Content with comparison charts, (3) Active Q&A section with thorough answers, (4) Strong review profile with use-case specific feedback."
        })
    
    if overall < 80:
        recommendations.append({
            "priority": "💡 Strategy",
            "title": "Build Brand Authority Across Platforms",
            "detail": "AI models learn from the open web. Create content on your website, YouTube, and social media that positions your brand as the expert in this category. The more authoritative content exists about your brand, the more likely AI will recommend it."
        })
    
    if analysis["engines_mentioning"] > 0 and overall >= 40:
        recommendations.append({
            "priority": "✅ Strength",
            "title": "You Have AI Visibility — Protect It",
            "detail": f"Your brand is recognized by {analysis['engines_mentioning']} out of {analysis['total_engines']} AI engines. Maintain this by consistently updating product content, responding to Q&A, and encouraging detailed customer reviews."
        })
    
    if not recommendations:
        recommendations.append({
            "priority": "✅ Excellent",
            "title": "Strong AI Visibility Across All Engines",
            "detail": f"Your brand is well-positioned across AI platforms. Continue your current strategy and monitor regularly for changes."
        })
    
    return recommendations
