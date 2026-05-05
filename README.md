# 🔍 AEO Diagnostic — AI Visibility Report Card

> **Discover how AI shopping assistants see your product vs. competitors.**

AEO (Answer Engine Optimization) Diagnostic helps e-commerce sellers understand how AI-powered shopping assistants — like Amazon Rufus, ChatGPT, and Google Gemini — recommend and rank their products when shoppers ask natural-language questions.

## 🎯 The Problem

AI assistants are becoming the new "search engine" for shoppers. When a customer asks *"What's the best magnesium supplement for seniors?"*, AI doesn't just list links — **it recommends specific brands.** If your brand isn't being recommended, you're invisible to a growing segment of buyers.

**Sellers have no way to know how AI sees their products.** Until now.

## 🚀 What This Tool Does

1. **You enter a shopper query** (e.g., "best running shoes for flat feet")
2. **You enter your brand** and competitor brands
3. **The tool queries 3 AI engines simultaneously:**
   - 🔵 Google Gemini (Google's AI)
   - 🟣 Meta Llama 3.3 via Groq (Open-source AI)
   - 🟢 Cohere Command R+ (Enterprise AI)
4. **Analyzes each response** for brand mentions, position, frequency, sentiment
5. **Generates a Report Card** with:
   - Overall AEO Score (0-100) with letter grade
   - Per-engine visibility scores
   - Radar chart visualization
   - Competitor comparison
   - Actionable recommendations
   - Downloadable PDF report

## 📸 Screenshots

*Screenshots will be added after deployment*

## 🛠️ Tech Stack

| Technology | Purpose |
|-----------|---------|
| **Python** | Core language |
| **Streamlit** | Web application framework |
| **Google Gemini API** | AI Engine #1 |
| **Groq API (Llama 3.3)** | AI Engine #2 |
| **Cohere API (Command R+)** | AI Engine #3 |
| **Plotly** | Interactive charts & visualizations |
| **fpdf2** | PDF report generation |

## ⚡ Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/aeo-diagnostic.git
cd aeo-diagnostic
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up API keys
Create a `.env` file in the root directory:
```env
GEMINI_API_KEY=your_gemini_key_here
GROQ_API_KEY=your_groq_key_here
COHERE_API_KEY=your_cohere_key_here
```

All API keys are **free**:
- Google Gemini: [aistudio.google.com](https://aistudio.google.com/apikey)
- Groq: [console.groq.com](https://console.groq.com)
- Cohere: [dashboard.cohere.com](https://dashboard.cohere.com/api-keys)

### 4. Run the app
```bash
streamlit run app.py
```

## 🏗️ Architecture

```
┌────────────────────────────────────────────┐
│           Streamlit Frontend (UI)          │
│    Input → Loading → Report Card → PDF     │
└──────────────────┬─────────────────────────┘
                   │
        ┌──────────▼──────────┐
        │   Query Engine      │
        │  ┌──────┐ ┌──────┐  │
        │  │Gemini│ │ Groq │  │
        │  └──────┘ └──────┘  │
        │  ┌──────┐           │
        │  │Cohere│           │
        │  └──────┘           │
        └──────────┬──────────┘
                   │
        ┌──────────▼──────────┐
        │  Analyzer Engine    │
        │  • Brand detection  │
        │  • Position scoring │
        │  • Competitor check │
        │  • Recommendations  │
        └─────────────────────┘
```

## 🤔 Why AEO Matters

Traditional SEO optimizes for search engine **rankings**. AEO optimizes for AI **recommendations**. As shopping assistants like Amazon Rufus become mainstream, the brands that AI mentions first will win. This tool gives sellers X-ray vision into how AI sees their products.

## 🔮 Future Improvements

- **Amazon Rufus integration** — directly test Amazon's own AI assistant
- **Historical tracking** — monitor how your AI visibility changes over time
- **Multi-query testing** — test multiple shopper queries at once
- **Competitor deep-dive** — detailed analysis of why competitors rank higher
- **Automated alerts** — get notified when your AI visibility changes
- **API endpoint** — integrate AEO diagnostics into existing tools

## 📄 License

MIT License

---

**Built for [Pixii AI](https://pixii.ai)** — Understanding how AI sees your products, so you can sell more.
