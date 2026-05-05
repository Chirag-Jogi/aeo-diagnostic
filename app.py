"""
AEO Diagnostic — AI Visibility Report Card
A tool for e-commerce sellers to understand how AI shopping assistants
see their products versus competitors.

Built for Pixii AI by Chirag
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import time
import io
from fpdf import FPDF
from query_engine import query_all_engines, query_openrouter, query_groq, query_nvidia, build_prompt
from analyzer import analyze_all_responses, generate_recommendations

# ──────────────────────────────────────────────────────────────
# PAGE CONFIG
# ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AEO Diagnostic — AI Visibility Report",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ──────────────────────────────────────────────────────────────
# CUSTOM CSS — Premium Dark Theme
# ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
    
    /* Global */
    .stApp {
        font-family: 'Inter', sans-serif;
    }
    
    /* Hero Section */
    .hero-container {
        text-align: center;
        padding: 2rem 1rem 1rem 1rem;
    }
    .hero-badge {
        display: inline-block;
        background: linear-gradient(135deg, #667eea33, #764ba233);
        border: 1px solid #667eea55;
        border-radius: 50px;
        padding: 6px 20px;
        font-size: 0.8rem;
        font-weight: 600;
        color: #a5b4fc;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 1rem;
    }
    .hero-title {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea, #764ba2, #f093fb);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        line-height: 1.2;
        margin-bottom: 0.5rem;
    }
    .hero-subtitle {
        font-size: 1.1rem;
        color: #94a3b8;
        max-width: 650px;
        margin: 0 auto 2rem auto;
        line-height: 1.6;
    }
    
    /* Score Card */
    .score-card {
        background: linear-gradient(145deg, #1e1e2e, #2a2a3e);
        border: 1px solid #333355;
        border-radius: 16px;
        padding: 1.8rem;
        text-align: center;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    .score-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 40px rgba(102, 126, 234, 0.15);
    }
    .score-big {
        font-size: 3.5rem;
        font-weight: 900;
        line-height: 1;
        margin: 0.5rem 0;
    }
    .score-label {
        font-size: 0.85rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-weight: 600;
    }
    .score-engine {
        font-size: 1rem;
        font-weight: 600;
        color: #e2e8f0;
        margin-bottom: 0.3rem;
    }
    
    /* Grade Badge */
    .grade-container {
        text-align: center;
        padding: 2rem;
    }
    .grade-circle {
        width: 140px;
        height: 140px;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 4rem;
        font-weight: 900;
        margin: 1rem auto;
        border: 4px solid;
        box-shadow: 0 0 40px rgba(102, 126, 234, 0.3);
    }
    .grade-label-text {
        font-size: 1.2rem;
        font-weight: 600;
        margin-top: 0.5rem;
    }
    
    /* Recommendation Cards */
    .rec-card {
        background: linear-gradient(145deg, #1a1a2e, #252540);
        border-left: 4px solid #667eea;
        border-radius: 0 12px 12px 0;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1rem;
    }
    .rec-priority {
        font-size: 0.8rem;
        font-weight: 700;
        margin-bottom: 0.3rem;
    }
    .rec-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #e2e8f0;
        margin-bottom: 0.4rem;
    }
    .rec-detail {
        font-size: 0.9rem;
        color: #94a3b8;
        line-height: 1.6;
    }
    
    /* Info Boxes */
    .info-box {
        background: linear-gradient(145deg, #0f172a, #1e293b);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    
    /* Divider */
    .section-divider {
        height: 2px;
        background: linear-gradient(90deg, transparent, #667eea44, transparent);
        margin: 2.5rem 0;
        border: none;
    }
    
    /* Engine tag */
    .engine-tag {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 2rem;
        color: #64748b;
        font-size: 0.85rem;
    }

    /* Hide Streamlit defaults */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.7rem 2.5rem;
        font-weight: 700;
        font-size: 1rem;
        letter-spacing: 0.5px;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
    }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────
# HELPER FUNCTIONS
# ──────────────────────────────────────────────────────────────

def get_score_color(score):
    """Return color based on score value."""
    if score >= 80:
        return "#00FF88"
    elif score >= 60:
        return "#88FF00"
    elif score >= 40:
        return "#FFD700"
    elif score >= 20:
        return "#FF8800"
    else:
        return "#FF4444"


def create_radar_chart(analyses):
    """Create a radar/spider chart showing brand visibility across engines."""
    successful = [a for a in analyses if a["success"]]
    if not successful:
        return None
    
    categories = [a["engine"] for a in successful]
    scores = [a["score"] for a in successful]
    
    # Close the polygon
    categories += [categories[0]]
    scores += [scores[0]]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=scores,
        theta=categories,
        fill='toself',
        fillcolor='rgba(102, 126, 234, 0.2)',
        line=dict(color='#667eea', width=3),
        marker=dict(size=10, color='#667eea'),
        name='Your Brand'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                gridcolor='#333355',
                linecolor='#333355',
                tickfont=dict(size=11, color='#94a3b8')
            ),
            angularaxis=dict(
                gridcolor='#333355',
                linecolor='#333355',
                tickfont=dict(size=13, color='#e2e8f0', family='Inter')
            ),
            bgcolor='rgba(0,0,0,0)'
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        showlegend=False,
        height=380,
        margin=dict(l=80, r=80, t=30, b=30),
        font=dict(family='Inter')
    )
    
    return fig


def create_competitor_chart(analyses, brand_name, competitors):
    """Create a grouped bar chart comparing brand vs competitor mentions."""
    successful = [a for a in analyses if a["success"]]
    if not successful:
        return None
    
    # Collect data
    all_brands = [brand_name] + [c.strip() for c in competitors if c.strip()]
    engine_names = [a["engine"] for a in successful]
    
    fig = go.Figure()
    
    colors = ['#667eea', '#f093fb', '#4ade80', '#fbbf24', '#f87171']
    
    for i, engine_analysis in enumerate(successful):
        counts = []
        for brand in all_brands:
            if brand == brand_name:
                counts.append(engine_analysis["mention_count"])
            else:
                comp_data = engine_analysis["competitor_data"].get(brand, {})
                counts.append(comp_data.get("count", 0))
        
        fig.add_trace(go.Bar(
            name=engine_analysis["engine"],
            x=all_brands,
            y=counts,
            marker_color=colors[i % len(colors)],
            marker_line=dict(width=0),
            opacity=0.9
        ))
    
    fig.update_layout(
        barmode='group',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            tickfont=dict(size=12, color='#e2e8f0', family='Inter'),
            gridcolor='#1e293b'
        ),
        yaxis=dict(
            title=dict(
                text="Mention Count",
                font=dict(size=12, color='#94a3b8', family='Inter')
            ),
            tickfont=dict(size=11, color='#94a3b8'),
            gridcolor='#1e293b'
        ),
        legend=dict(
            font=dict(color='#e2e8f0', size=12, family='Inter'),
            bgcolor='rgba(0,0,0,0)'
        ),
        height=380,
        margin=dict(l=50, r=20, t=20, b=50),
        font=dict(family='Inter')
    )
    
    return fig


def create_score_gauge(score, engine_name):
    """Create a gauge chart for individual engine score."""
    color = get_score_color(score)
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number=dict(font=dict(size=42, color=color, family='Inter'), suffix=""),
        gauge=dict(
            axis=dict(range=[0, 100], tickwidth=1, tickcolor='#333', dtick=25,
                     tickfont=dict(size=10, color='#666')),
            bar=dict(color=color, thickness=0.7),
            bgcolor='#1a1a2e',
            borderwidth=2,
            bordercolor='#333355',
            steps=[
                dict(range=[0, 20], color='#1a0a0a'),
                dict(range=[20, 40], color='#1a1400'),
                dict(range=[40, 60], color='#1a1a00'),
                dict(range=[60, 80], color='#0a1a0a'),
                dict(range=[80, 100], color='#001a0a')
            ],
        )
    ))
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        height=200,
        margin=dict(l=30, r=30, t=30, b=10),
        font=dict(family='Inter')
    )
    
    return fig


def generate_pdf_report(analysis, brand_name, query, recommendations):
    """Generate a PDF report card."""
    
    def sanitize(text):
        """Remove emojis and replace special unicode chars for PDF compatibility."""
        import re
        # Replace em/en dashes with regular dashes
        text = text.replace('\u2014', '-').replace('\u2013', '-')
        # Replace smart quotes
        text = text.replace('\u2018', "'").replace('\u2019', "'")
        text = text.replace('\u201c', '"').replace('\u201d', '"')
        # Remove emojis and other non-latin-1 characters
        text = re.sub(r'[^\x00-\xff]', '', text)
        return text.strip()
    
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    # Title
    pdf.set_font("Helvetica", "B", 24)
    pdf.cell(0, 15, "AEO Diagnostic Report", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(0, 8, "AI Visibility Report Card", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(10)
    
    # Query Info
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "Query Details", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, sanitize(f"Search Query: {query}"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, sanitize(f"Brand Analyzed: {brand_name}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    
    # Overall Score
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, sanitize(f"Overall AEO Score: {analysis['overall_score']}/100 (Grade: {analysis['grade']})"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, sanitize(f"Verdict: {analysis['grade_label']}"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, sanitize(f"Visible on: {analysis['engines_mentioning']} / {analysis['total_engines']} AI engines"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)
    
    # Per Engine Breakdown
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "Per-Engine Breakdown", new_x="LMARGIN", new_y="NEXT")
    
    for eng in analysis["per_engine"]:
        if eng["success"]:
            pdf.set_font("Helvetica", "B", 12)
            pdf.cell(0, 8, sanitize(f"{eng['engine']} ({eng['model']}) - Score: {eng['score']}/100"), new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 10)
            pdf.cell(0, 6, sanitize(f"  Brand Mentioned: {'Yes' if eng['brand_mentioned'] else 'No'} | Position: {eng['position_label']} | Mentions: {eng['mention_count']}"), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(3)
    
    pdf.ln(5)
    
    # Recommendations
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "Recommendations", new_x="LMARGIN", new_y="NEXT")
    
    for rec in recommendations:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, sanitize(f"{rec['priority']} {rec['title']}"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 6, sanitize(rec['detail']))
        pdf.ln(3)
    
    # Footer
    pdf.ln(10)
    pdf.set_font("Helvetica", "I", 9)
    pdf.cell(0, 7, "Generated by AEO Diagnostic Tool | Built for Pixii AI", new_x="LMARGIN", new_y="NEXT", align="C")
    
    pdf_buffer = io.BytesIO()
    pdf.output(pdf_buffer)
    pdf_buffer.seek(0)
    return pdf_buffer.getvalue()


# ──────────────────────────────────────────────────────────────
# MAIN APP
# ──────────────────────────────────────────────────────────────

def main():
    # ─── HERO SECTION ───
    st.markdown("""
    <div class="hero-container">
        <div class="hero-badge">🔍 Answer Engine Optimization</div>
        <div class="hero-title">AEO Diagnostic</div>
        <div class="hero-subtitle">
            Discover how AI shopping assistants see your product. 
            Get a visibility report card across Google, Meta, and NVIDIA AI engines — 
            and learn how to rank higher in AI-powered recommendations.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # ─── INPUT FORM ───
    with st.container():
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown("### 🎯 Enter Your Product Details")
            
            query = st.text_input(
                "**Shopper Query**",
                placeholder="e.g., best magnesium supplement for seniors",
                help="What would a shopper ask an AI assistant about your product category?"
            )
            
            brand_name = st.text_input(
                "**Your Brand Name**",
                placeholder="e.g., Nature Made",
                help="The brand name you want to track visibility for"
            )
            
            competitors_input = st.text_input(
                "**Competitor Brands** (comma-separated)",
                placeholder="e.g., NOW Foods, Doctor's Best, Life Extension",
                help="Enter 2-5 competitor brand names separated by commas"
            )
            
            st.markdown("")  # spacing
            
            run_button = st.button("🚀 Run AEO Diagnostic", width='stretch', type="primary")
    
    # ─── PROCESSING ───
    if run_button:
        if not query or not brand_name:
            st.error("⚠️ Please enter both a shopper query and your brand name.")
            return
        
        competitors = [c.strip() for c in competitors_input.split(",") if c.strip()] if competitors_input else []
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        # ─── Query AI Engines with progress ───
        progress_container = st.empty()
        status_text = st.empty()
        progress_bar = st.progress(0)
        
        status_text.markdown("🔵 **Querying OpenRouter AI...**")
        progress_bar.progress(10)
        
        engine_results = []
        
        # Query OpenRouter (Google Gemma / DeepSeek)
        prompt = build_prompt(query)
        
        result_or = query_openrouter(prompt)
        engine_results.append(result_or)
        progress_bar.progress(33)
        
        if result_or["success"]:
            status_text.markdown("✅ OpenRouter responded &nbsp;|&nbsp; 🟣 **Querying Meta AI (Llama)...**")
        else:
            status_text.markdown(f"⚠️ OpenRouter error &nbsp;|&nbsp; 🟣 **Querying Meta AI (Llama)...**")
        
        # Query Groq
        result_groq = query_groq(prompt)
        engine_results.append(result_groq)
        progress_bar.progress(66)
        
        if result_groq["success"]:
            status_text.markdown("✅ OpenRouter ✅ Meta AI &nbsp;|&nbsp; 🟢 **Querying NVIDIA AI...**")
        else:
            status_text.markdown(f"✅ OpenRouter ⚠️ Meta AI &nbsp;|&nbsp; 🟢 **Querying NVIDIA AI...**")
        
        # Query NVIDIA
        result_nv = query_nvidia(prompt)
        engine_results.append(result_nv)
        progress_bar.progress(90)
        
        status_text.markdown("📊 **Analyzing responses...**")
        time.sleep(0.5)
        
        # Analyze
        analysis = analyze_all_responses(engine_results, brand_name, competitors)
        recommendations = generate_recommendations(analysis, brand_name)
        
        progress_bar.progress(100)
        time.sleep(0.3)
        
        # Clear progress indicators
        progress_container.empty()
        status_text.empty()
        progress_bar.empty()
        
        # ─── Store results in session state ───
        st.session_state['analysis'] = analysis
        st.session_state['recommendations'] = recommendations
        st.session_state['brand_name'] = brand_name
        st.session_state['query'] = query
        st.session_state['competitors'] = competitors
        st.session_state['engine_results'] = engine_results
    
    # ─── DISPLAY RESULTS ───
    if 'analysis' in st.session_state:
        analysis = st.session_state['analysis']
        recommendations = st.session_state['recommendations']
        brand_name = st.session_state['brand_name']
        query = st.session_state['query']
        competitors = st.session_state['competitors']
        
        # ═══ OVERALL SCORE ═══
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        col_grade, col_stats = st.columns([1, 2])
        
        with col_grade:
            grade_color = analysis['grade_color']
            st.markdown(f"""
            <div class="grade-container">
                <div class="score-label">Overall AEO Grade</div>
                <div class="grade-circle" style="color: {grade_color}; border-color: {grade_color};">
                    {analysis['grade']}
                </div>
                <div class="score-big" style="color: {grade_color};">{analysis['overall_score']}</div>
                <div class="score-label">out of 100</div>
                <div class="grade-label-text" style="color: {grade_color};">{analysis['grade_label']}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col_stats:
            st.markdown("### 📊 Visibility Overview")
            
            stat1, stat2, stat3 = st.columns(3)
            with stat1:
                st.metric("AI Engines Tested", analysis['total_engines'])
            with stat2:
                st.metric("Engines Mentioning You", f"{analysis['engines_mentioning']}/{analysis['total_engines']}")
            with stat3:
                avg_mentions = sum(e['mention_count'] for e in analysis['per_engine'] if e['success']) / max(1, sum(1 for e in analysis['per_engine'] if e['success']))
                st.metric("Avg. Mentions", f"{avg_mentions:.1f}")
            
            st.markdown(f"""
            <div class="info-box">
                <strong>What this means:</strong><br>
                When shoppers ask AI assistants <em>"{query}"</em>, your brand 
                <strong>{brand_name}</strong> is {'✅ recognized' if analysis['engines_mentioning'] > 0 else '❌ NOT recognized'} 
                by {analysis['engines_mentioning']} out of {analysis['total_engines']} major AI engines.
                {f"This gives you a <strong>{analysis['grade']}</strong> grade." if analysis['engines_mentioning'] > 0 else " You need to significantly improve your AI visibility."}
            </div>
            """, unsafe_allow_html=True)
        
        # ═══ PER-ENGINE SCORES ═══
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        st.markdown("### 🤖 Per-Engine Breakdown")
        
        engine_cols = st.columns(len(analysis['per_engine']))
        
        for idx, (col, eng) in enumerate(zip(engine_cols, analysis['per_engine'])):
            with col:
                if eng["success"]:
                    score_color = get_score_color(eng['score'])
                    st.markdown(f"""
                    <div class="score-card">
                        <div class="score-engine">{eng['icon']} {eng['engine']}</div>
                        <div style="font-size: 0.8rem; color: #64748b;">{eng['model']}</div>
                        <div class="score-big" style="color: {score_color};">{eng['score']}</div>
                        <div class="score-label">Visibility Score</div>
                        <div style="margin-top: 0.8rem; font-size: 0.9rem;">
                            {'✅' if eng['brand_mentioned'] else '❌'} 
                            {'Mentioned' if eng['brand_mentioned'] else 'Not Mentioned'}
                        </div>
                        <div style="font-size: 0.85rem; color: #94a3b8; margin-top: 0.3rem;">
                            {eng['position_label']}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="score-card" style="border-color: #FF4444;">
                        <div class="score-engine">{eng['icon']} {eng['engine']}</div>
                        <div style="color: #FF4444; margin-top: 1rem;">⚠️ Error</div>
                        <div style="font-size: 0.8rem; color: #94a3b8; margin-top: 0.5rem;">{eng.get('error', 'Unknown error')[:80]}</div>
                    </div>
                    """, unsafe_allow_html=True)
        
        # ═══ CHARTS ═══
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        chart_col1, chart_col2 = st.columns(2)
        
        with chart_col1:
            st.markdown("### 🕸️ Visibility Radar")
            radar_fig = create_radar_chart(analysis['per_engine'])
            if radar_fig:
                st.plotly_chart(radar_fig, width='stretch', config={'displayModeBar': False})
        
        with chart_col2:
            st.markdown("### 📊 Brand Mention Comparison")
            if competitors:
                comp_fig = create_competitor_chart(analysis['per_engine'], brand_name, competitors)
                if comp_fig:
                    st.plotly_chart(comp_fig, width='stretch', config={'displayModeBar': False})
            else:
                st.info("Add competitor brands to see a comparison chart.")
        
        # ═══ RECOMMENDATIONS ═══
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        st.markdown("### 💡 Actionable Recommendations")
        
        for rec in recommendations:
            border_color = "#FF4444" if "Critical" in rec['priority'] else "#FFD700" if "Important" in rec['priority'] else "#667eea" if "Strategy" in rec['priority'] else "#00FF88"
            st.markdown(f"""
            <div class="rec-card" style="border-left-color: {border_color};">
                <div class="rec-priority">{rec['priority']}</div>
                <div class="rec-title">{rec['title']}</div>
                <div class="rec-detail">{rec['detail']}</div>
            </div>
            """, unsafe_allow_html=True)
        
        # ═══ RAW RESPONSES ═══
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        st.markdown("### 📝 Raw AI Responses")
        st.markdown("*See exactly what each AI engine said about your product category.*")
        
        for eng in analysis['per_engine']:
            if eng["success"]:
                with st.expander(f"{eng['icon']} {eng['engine']} ({eng['model']}) — Score: {eng['score']}/100"):
                    if eng['snippet']:
                        st.markdown(f"**🔍 Brand Context:**")
                        st.info(eng['snippet'])
                    st.markdown("**Full Response:**")
                    st.markdown(eng['raw_response'])
        
        # ═══ PDF DOWNLOAD ═══
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        # Generate PDF and create base64 download link (bypasses IDM)
        if 'pdf_bytes' not in st.session_state or st.session_state.get('pdf_brand') != brand_name:
            st.session_state['pdf_bytes'] = generate_pdf_report(analysis, brand_name, query, recommendations)
            st.session_state['pdf_brand'] = brand_name
        
        import base64
        b64_pdf = base64.b64encode(st.session_state['pdf_bytes']).decode('utf-8')
        clean_brand = brand_name.strip().replace(' ', '_').replace("'", "")
        pdf_filename = f"AEO_Visibility_Report_{clean_brand}.pdf"
        
        download_link = f'''
        <div style="text-align: center; margin: 20px 0;">
            <a href="data:application/pdf;base64,{b64_pdf}" 
               download="{pdf_filename}"
               style="
                   background: linear-gradient(135deg, #667eea, #764ba2);
                   color: white;
                   padding: 14px 40px;
                   border-radius: 10px;
                   text-decoration: none;
                   font-weight: 600;
                   font-size: 16px;
                   font-family: 'Inter', sans-serif;
                   display: inline-block;
                   transition: all 0.3s ease;
                   box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
               "
               onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 6px 20px rgba(102,126,234,0.5)'"
               onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 4px 15px rgba(102,126,234,0.3)'"
            >📄 Download PDF Report</a>
        </div>
        '''
        st.markdown(download_link, unsafe_allow_html=True)
        
        # ─── FOOTER ───
        st.markdown("""
        <div class="footer">
            <strong>AEO Diagnostic</strong> — Built for Pixii AI<br>
            Powered by OpenRouter, Meta Llama (via Groq), and NVIDIA AI<br>
            <em>Understanding how AI sees your products, so you can sell more.</em>
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
