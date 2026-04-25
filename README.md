# SafeScan — Know What You're Putting On Your Body

> Affordable products shouldn't come with hidden health costs.

Built for the **UMD Claude Builder Club Hackathon — Track 1: Health & Wellbeing**

---

## The Problem

Low-income communities disproportionately rely on dollar stores and budget brands for everyday products — cosmetics, hair care, cleaning supplies, personal hygiene. These products frequently contain chemical ingredients with known or suspected carcinogenic properties. The people most affected:

- Cannot afford to see a doctor for preventive care
- Cannot read or understand ingredient labels (language barriers, scientific jargon)
- Have no trusted resource that translates toxicology research into plain language
- Are not the target audience for mainstream "clean beauty" or "non-toxic" marketing

The information exists — it's buried in EPA databases, PubChem, and peer-reviewed research. It has never been made accessible to the people who need it most.

---

## The Solution

**SafeScan** is an AI-powered ingredient safety checker designed for underserved communities. Users type or photograph a product's ingredient list and receive:

1. A plain-language carcinogenicity risk assessment for each ingredient
2. An explanation of *why* it's a concern and what the science says
3. Affordable, safer alternative product suggestions at similar price points
4. If already exposed — what symptoms to watch for and where to get free screening

---

## How It Works

### Core ML Model

At the heart of SafeScan is a **regularized XGBoost classifier** trained on 2,020 chemical compounds, predicting whether a substance is carcinogenic based on its molecular structure.

| Metric | Validation Score |
|--------|-----------------|
| F1-Score | 0.7596 |
| ROC-AUC | 0.7746 |
| Recall | 0.7129 |
| Specificity | 0.6914 |
| Precision | 0.8179 |

- **Training data**: 2,020 compounds (700 non-carcinogenic, 1,320 carcinogenic)
- **Features**: Top 20 molecular descriptors selected from 130 computed features
- **Algorithm**: XGBoost with L1/L2 regularization, class-imbalance correction via `scale_pos_weight`
- **Validation**: 5-fold stratified cross-validation

### Full Pipeline

```
User Input (ingredient name, e.g. "Titanium Dioxide")
        │
        ▼
PubChem API  ──→  SMILES string (molecular structure)
        │
        ▼
RDKit  ──→  130 molecular descriptors computed
        │
        ▼
Feature selection  ──→  Top 20 features
        │
        ▼
XGBoost Model  ──→  Carcinogenicity probability score (0–1)
        │
        ▼
Claude API  ──→  Plain-language explanation + multilingual support
        │
        ▼
Output:
  · Risk level (Low / Medium / High)
  · Why it's a concern (in simple English, Spanish, Korean, etc.)
  · Safer affordable alternatives
  · Free clinic locator (FQHC lookup by zip code)
```

---

## Features

### Ingredient Risk Scanner
- Input a single ingredient name or paste a full ingredient list
- Each ingredient is assessed individually against the carcinogenicity model
- Results ranked by risk level

### Plain-Language AI Explanation (Claude)
- No jargon — written at a 6th-grade reading level
- Explains the biological mechanism in simple terms
- Contextualizes the risk: "long-term daily skin contact" vs. "one-time use"

### Multilingual Support
- Claude translates all output into the user's preferred language
- Priority languages: Spanish, Korean, Tagalog, Mandarin, French Creole

### Safer Alternative Suggestions
- Claude recommends substitute products available at Dollar Tree, Walmart, or Amazon under $5
- Prioritizes non-carcinogenic ingredient profiles

### Free Clinic Connector
- Users who are concerned about prior exposure enter their zip code
- App surfaces nearby Federally Qualified Health Centers (FQHCs) offering free or sliding-scale cancer screenings
- Powered by HRSA's public API

---

## Example User Flow

**Maria** buys a $1.50 hair relaxer from Dollar Tree. She's used it for years.

1. She opens SafeScan and types: `"sodium hydroxide, mineral oil, petrolatum, fragrance, formaldehyde"`
2. SafeScan runs each ingredient through the pipeline
3. Results:
   - `formaldehyde` → **High Risk** (0.89 probability) — "Known human carcinogen. Linked to leukemia with repeated inhalation."
   - `fragrance` → **Medium Risk** (0.61) — "Unspecified mixture. May contain phthalates, some of which are carcinogenic."
   - `petrolatum` → **Low Risk** (0.21) — "Generally safe when refined. Watch for unrefined petroleum-based products."
4. Claude: *"This product contains formaldehyde, a chemical the WHO classifies as a known cause of cancer, especially with repeated use. You may want to switch to [safer product name], available for $2.25 at Walmart."*
5. Maria enters zip code `20740` → nearest free cancer screening clinic appears: 3.2 miles away.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| ML Model | XGBoost (trained, Python) |
| Molecular Features | RDKit |
| Chemical Lookup | PubChem REST API |
| AI Explanation | Claude API (`claude-sonnet-4-6`) |
| Free Clinic Data | HRSA FQHC API |
| Backend | FastAPI (Python) |
| Frontend | Streamlit |

---

## Why This Matters

The "clean beauty" movement has successfully pushed non-toxic products into premium markets. The communities most exposed to harmful chemicals are the ones priced out of that market entirely. SafeScan doesn't ask users to spend more — it gives them the information to make safer choices within their existing budget.

**This is what AI-powered health equity looks like.**

---

## Responsible AI Considerations

- **Model uncertainty is shown**: Results include a confidence score. Low-confidence predictions are flagged.
- **Not a medical diagnosis**: All output includes a clear disclaimer that this tool screens for risk, not disease.
- **No data stored**: User inputs are not logged or retained.
- **Bias acknowledgment**: Training data skews toward compounds studied in Western research contexts. Gaps in coverage are disclosed.
- **Escalation path**: Users showing symptoms are always directed to human healthcare providers, never kept in the app loop.

---

## Team

Built at the UMD Claude Builder Club Hackathon, 2026.
