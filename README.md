# Daily Brew — Full-Stack E-Commerce & AI Customer Assistant

> **Gutbasket Associate Software Engineer Internship Assignment**  
> A complete two-part solution for the fictional specialty cold brew brand **Daily Brew**, combining a dynamic JSON-driven React e-commerce storefront (**Part A**) with a token-optimized, safety-hardened AI customer support assistant (**Part B**).

---

## Table of Contents

1. [Repository Structure](#repository-structure)
2. [Project Overview](#project-overview)
3. [Part A — Dynamic Cold Brew E-Commerce Product Page](#part-a--dynamic-cold-brew-e-commerce-product-page)
   - [Features & Architecture](#part-a-features--architecture)
   - [Directory Layout](#part-a-directory-layout)
   - [Data Schemas](#part-a-data-schemas)
   - [Setup, Running & Testing](#part-a-setup-running--testing)
4. [Part B — Brew Buddy AI Customer Support Assistant](#part-b--brew-buddy-ai-customer-support-assistant)
   - [Features & Architecture](#part-b-features--architecture)
   - [Directory Layout](#part-b-directory-layout)
   - [Setup & Environment Configuration](#part-b-setup--environment-configuration)
   - [Running the App, Benchmarks & Tests](#part-b-running-the-app-benchmarks--tests)
5. [Pre-Push GitHub Checklist](#pre-push-github-checklist)

---

## Repository Structure

```text
Assignment/
├── Part-A/                          # Dynamic Cold Brew E-Commerce Product Page (React + Vite)
│   ├── public/
│   │   ├── data/
│   │   │   ├── offer-config.json    # Time-gated promotional banner configuration
│   │   │   └── products/            # Catalog index & individual SKU JSON files
│   │   └── images/                  # Product hero, pack, pour photos & SVG fallback
│   ├── src/
│   │   ├── components/              # Modular storefront UI components
│   │   ├── utils/                   # Schema validators, offer & checkout helpers
│   │   ├── App.jsx                  # Main storefront state & layout orchestrator
│   │   ├── main.jsx                 # React DOM entry point
│   │   └── styles.css               # Responsive coffee-brand design system
│   ├── tests/                       # Node.js unit & Vite SSR rendering tests
│   └── package.json
│
├── Part-B/                          # Brew Buddy AI Customer Support Assistant (Python + Streamlit)
│   ├── app/
│   │   ├── config.py                # Environment, provider & pricing configuration
│   │   ├── history.py               # SQLite & JSON chat history persistence
│   │   ├── llm.py                   # Google Gemini & Groq LLM client wrappers
│   │   ├── pipeline.py              # Baseline vs. Optimized orchestration pipeline
│   │   ├── prompts.py               # Grounded system prompts & context builders
│   │   ├── retrieval.py             # Okapi BM25 + Hinglish synonym search engine
│   │   └── safety.py                # Deterministic medical, escalation & tone guardrails
│   ├── kb/
│   │   └── daily_brew_kb.json       # 18-entry structured Daily Brew knowledge base
│   ├── eval/
│   │   ├── questions.json           # 15-question multi-category evaluation suite
│   │   ├── expected.json            # Ground-truth rubric & keyword expectations
│   │   └── report.md                # Evaluation methodology & benchmark analysis
│   ├── tests/                       # Pytest unit & Streamlit AppTest integration tests
│   ├── ui/
│   │   └── streamlit_app.py         # Coffee-themed interactive web UI
│   ├── baseline.py                  # Full-KB baseline CLI runner
│   ├── optimized.py                 # Retrieval-augmented optimized CLI runner
│   ├── evaluate.py                  # Token, latency & cost benchmark runner
│   ├── requirements.txt
│   └── .env.example
│
└── README.md                        # Unified documentation for Part A and Part B
```

---

## Project Overview

| Module | Folder | Stack | Objective |
| :--- | :--- | :--- | :--- |
| **Part A: Storefront** | `Part-A/` | React 19, Vite 8, JavaScript (ESM), CSS3, Lucide React, `oxlint`, `node --test` | Reusable, schema-validated product page supporting 4 Cold Brew 6-pack SKUs, time-gated promotional banners, interactive cart/demo checkout, and order history. |
| **Part B: Brew Buddy AI** | `Part-B/` | Python 3.11+, Google Gemini (`google-genai`), Groq (`groq`), Streamlit, SQLite, `pytest` | Customer support assistant comparing a full-KB baseline against a BM25 + Hinglish retrieval pipeline with deterministic safety guardrails and token/cost benchmarking. |

---

## Part A — Dynamic Cold Brew E-Commerce Product Page

A responsive, mobile-first e-commerce product detail page built so merchandising and marketing teams can launch new flavors or schedule promotions strictly via JSON configuration—without modifying React component code.

### Part A: Features & Architecture

1. **Multi-SKU Dynamic Product Switching**
   - Supports four Daily Brew Cold Brew 6-pack SKUs via URL query parameter (`?product=classic-cold-brew`) or the in-page flavor selector:
     - **Classic Cold Brew — 6 Pack** (`classic-cold-brew`)
     - **Hazelnut Cold Brew — 6 Pack** (`hazelnut-cold-brew`)
     - **Vanilla Cold Brew — 6 Pack** (`vanilla-cold-brew`)
     - **Dark Mocha Cold Brew — 6 Pack** (`mocha-cold-brew`)
2. **Time-Gated Offer Banner (`OfferBanner.jsx`)**
   - Reads `public/data/offer-config.json` and evaluates `enabled`, `startDate`, and `endDate` against the active clock (supports `?now=<ISO_TIMESTAMP>` override for QA testing).
   - Displays promo code `BREW15` (`15% off first order`) with one-click copy-to-clipboard feedback and automatic hiding outside the active date window.
3. **Interactive Product Gallery (`ProductGallery.jsx`)**
   - Displays hero, pack, and pour photography with thumbnail switching and automatic fallback to `/images/coffee-fallback.svg` if an asset fails to load.
4. **Shopping Cart, Demo Checkout & Order History**
   - **Quantity Stepper**: Clamps item quantities between `1` and `20`.
   - **Cart Drawer (`CartDrawer.jsx`)**: Slide-out cart supporting quantity updates, item removal, subtotal calculation, and promo code application.
   - **Demo Checkout (`DemoCheckoutModal.jsx`)**: Validates shipping/contact inputs and generates realistic demo order confirmations.
   - **Order History (`OrderHistoryDrawer.jsx`)**: Persists completed demo orders in `localStorage` so users can inspect past purchases.
5. **Defensive Runtime Schema Validation (`src/utils/validators.js`)**
   - Validates `catalog.json`, individual product JSON files, and `offer-config.json` before rendering.
   - Displays a clean error recovery panel (`ErrorStatePanel.jsx`) if malformed JSON is encountered, preventing blank-screen crashes.

### Part A: Directory Layout

```text
Part-A/
├── index.html
├── package.json
├── vite.config.js
├── .oxlintrc.json
├── public/
│   ├── favicon.svg
│   ├── data/
│   │   ├── offer-config.json
│   │   └── products/
│   │       ├── catalog.json
│   │       ├── classic-cold-brew.json
│   │       ├── hazelnut-cold-brew.json
│   │       ├── mocha-cold-brew.json
│   │       └── vanilla-cold-brew.json
│   └── images/
│       ├── classic-can-hero.jpg / classic-can-pack.jpg / classic-can-pour.jpg
│       ├── hazelnut-can-hero.jpg / hazelnut-can-pack.jpg / hazelnut-walnut-pour.jpg
│       ├── mocha-hero.jpg / mocha-pack.jpg / mocha-pour.jpg
│       ├── vanilla-hero.jpg / vanilla-pack.jpg / vanilla-pour.jpg
│       └── coffee-fallback.svg
├── src/
│   ├── main.jsx
│   ├── App.jsx
│   ├── styles.css
│   ├── components/
│   │   ├── StoreHeader.jsx
│   │   ├── OfferBanner.jsx
│   │   ├── ProductGallery.jsx
│   │   ├── ProductDetails.jsx
│   │   ├── KeyFeaturesSection.jsx
│   │   ├── NutritionSection.jsx
│   │   ├── TrustBadgesSection.jsx
│   │   ├── ReviewsSection.jsx
│   │   ├── FaqSection.jsx
│   │   ├── CartDrawer.jsx
│   │   ├── DemoCheckoutModal.jsx
│   │   ├── OrderHistoryDrawer.jsx
│   │   ├── ErrorStatePanel.jsx
│   │   └── StoreFooter.jsx
│   └── utils/
│       ├── validators.js
│       ├── offer.js
│       ├── checkout.js
│       └── orderHistory.js
└── tests/
    ├── validators.test.js
    ├── offer.test.js
    ├── checkout.test.js
    ├── orderHistory.test.js
    └── app.render.test.js
```

### Part A: Data Schemas

- **`public/data/offer-config.json`**
  ```json
  {
    "enabled": true,
    "badgeText": "LIMITED OFFER",
    "message": "Get 15% off your first Cold Brew 6-Pack order",
    "promoCode": "BREW15",
    "discountPercent": 15,
    "startDate": "2026-01-01T00:00:00Z",
    "endDate": "2026-12-31T23:59:59Z"
  }
  ```
- **`public/data/products/<slug>.json`**
  Contains `id`, `slug`, `name`, `tagline`, `price`, `compareAtPrice`, `currency`, `packSize`, `rating`, `reviewCount`, `inStock`, `images[]`, `tastingNotes[]`, `keyFeatures[]`, `nutrition`, `trustBadges[]`, `reviews[]`, and `faqs[]`.

### Part A: Setup, Running & Testing

```bash
cd Part-A

# 1. Install dependencies
npm install

# 2. Start the Vite development server (http://localhost:5173)
npm run dev

# 3. Run static linting (oxlint)
npm run lint

# 4. Run unit & Vite SSR rendering tests
npm test

# 5. Build production bundle (outputs to dist/)
npm run build
```

---

## Part B — Brew Buddy AI Customer Support Assistant

**Brew Buddy** is an AI customer support assistant for Daily Brew that demonstrates how to evolve a naive full-context LLM prompt (`baseline.py`) into a production-ready, token-efficient, safety-guarded RAG pipeline (`optimized.py`).

### Part B: Features & Architecture

1. **Baseline vs. Optimized Architecture**
   - **Baseline (`baseline.py`)**: Injects the entire 18-entry JSON knowledge base into every prompt—resulting in high input token usage, higher latency, and greater susceptibility to off-topic drift.
   - **Optimized (`optimized.py` + `app/pipeline.py`)**:
     1. Runs **pre-generation safety checks** (`app/safety.py`).
     2. Retrieves only the **top-3 relevant KB entries** using **Okapi BM25** with custom **Hinglish synonym expansion** (`app/retrieval.py`).
     3. Builds a compact, strictly grounded prompt (`app/prompts.py`) enforcing concise, warm responses with source attribution.
     4. Applies **post-generation safety guardrails** to guarantee medical disclaimers and human escalation rules.
2. **Hinglish & Natural Language Retrieval (`app/retrieval.py`)**
   - Tokenizes queries with stop-word removal and maps Hinglish phrases (e.g., *neend*, *raat*, *pet*, *acidity*, *sugar*, *delivery*, *paisa wapas*, *order kahan hai*) to canonical English KB terms before scoring via Okapi BM25 ($k_1 = 1.5, b = 0.75$).
3. **Deterministic Safety Guardrails (`app/safety.py`)**
   - **Medical / Health Caution**: Detects pregnancy, breastfeeding, heart conditions, blood pressure, anxiety, ulcer, or caffeine sensitivity queries and enforces a clear physician-consultation disclaimer alongside factual caffeine numbers (180 mg per 250 ml can).
   - **Order Escalation (`DB-XXXXX`)**: Detects order-tracking, damaged-can, or refund requests; asks for a valid `DB-XXXXX` order ID if missing, or escalates to human support (`support@dailybrew.in`) when an order ID is provided.
   - **Frustration & Empathy Handling**: Detects upset/angry tone and responds with calm empathy and immediate escalation options.
   - **Off-Topic Redirection**: Politely declines non-Daily Brew topics (coding, politics, math, general trivia) without hallucinating.
4. **Multi-Provider LLM & Benchmarking (`app/llm.py` & `evaluate.py`)**
   - Supports **Google Gemini** (`google-genai`) and **Groq** (`groq`), recording exact input/output token counts, end-to-end latency (ms), and estimated per-query USD cost.
5. **Interactive Streamlit Web UI (`ui/streamlit_app.py`)**
   - Custom coffee-house visual theme with quick-prompt chips, live mode toggle (**Optimized** vs. **Baseline**), real-time token/latency/cost telemetry badges, retrieved KB source inspection, and persistent chat history (`app/history.py`).

### Part B: Directory Layout

```text
Part-B/
├── baseline.py                  # Full-KB baseline CLI entrypoint
├── optimized.py                 # BM25 + Guardrails optimized CLI entrypoint
├── evaluate.py                  # 15-question benchmark runner
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variable template
├── app/
│   ├── __init__.py
│   ├── config.py                # Settings, provider selection & token pricing
│   ├── history.py               # SQLite conversation history store
│   ├── llm.py                   # Gemini & Groq API clients with retry/usage tracking
│   ├── pipeline.py              # Core answer_baseline() & answer_optimized() pipelines
│   ├── prompts.py               # System instructions & grounded prompt formatters
│   ├── retrieval.py             # Okapi BM25 + Hinglish synonym expansion retriever
│   └── safety.py                # Pre/post deterministic safety & escalation rules
├── kb/
│   └── daily_brew_kb.json       # 18 structured product, shipping, storage & policy entries
├── eval/
│   ├── questions.json           # 15 test queries (product, Hinglish, medical, escalation, off-topic)
│   ├── expected.json            # Expected intents, keywords & safety behaviors
│   └── report.md                # Evaluation findings & baseline vs. optimized comparison
├── ui/
│   └── streamlit_app.py         # Interactive Streamlit customer support interface
└── tests/
    ├── test_retrieval.py        # BM25 & Hinglish retrieval unit tests
    ├── test_safety.py           # Medical, order ID & off-topic guardrail tests
    ├── test_pipeline.py         # End-to-end pipeline mock & telemetry tests
    └── test_ui.py               # Streamlit AppTest UI integration tests
```

### Part B: Setup & Environment Configuration

```bash
cd Part-B

# 1. Create and activate a virtual environment
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.example .env
```

Edit `Part-B/.env` and add your API key for either **Gemini** or **Groq**:

```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash

# Optional Groq configuration:
# LLM_PROVIDER=groq
# GROQ_API_KEY=your_groq_api_key_here
# GROQ_MODEL=llama-3.1-8b-instant
```

### Part B: Running the App, Benchmarks & Tests

```bash
# Launch the interactive Streamlit web UI
streamlit run ui/streamlit_app.py

# Run single queries from the CLI (Baseline vs. Optimized)
python baseline.py "How much caffeine is in Daily Brew?"
python optimized.py "Raat ko peene se neend kharab hogi kya?"

# Run the 15-question evaluation benchmark (compares Baseline vs. Optimized)
python evaluate.py

# Run the full automated test suite
python -m pytest -v
```

---

## Pre-Push GitHub Checklist

Before committing and pushing this repository to GitHub, ensure local secrets and build caches are excluded by `.gitignore`:

- [ ] **Exclude `Part-B/.env`**: Never commit live API keys (`GEMINI_API_KEY`, `GROQ_API_KEY`). Only commit `Part-B/.env.example`.
- [ ] **Exclude `Part-A/node_modules/` & `Part-A/dist/`**: Keep dependency and build folders out of version control so the repository stays lightweight.
- [ ] **Exclude `Part-B/data/*.db` & `__pycache__/`**: Avoid committing local SQLite history files and Python bytecode caches.