import os
import json
import re
import anthropic

GENOTOXICITY_SYSTEM_PROMPT = """You are a genotoxicology expert specializing in consumer product safety.

## Your Task
You will receive an image of a consumer product label or ingredient list.

Step 1 — Extract ALL chemical ingredients visible in the image.
Step 2 — For each ingredient, classify it as GENOTOXIC (1) or NOT GENOTOXIC (0).

## Genotoxicity Definition
Genotoxicity = a chemical's ability to damage DNA, cause mutations, or break chromosomes.
Includes: Ames test-positive mutagens, clastogens, DNA strand-break inducers, DNA adduct formers.

## Well-Known Genotoxic Agents in Consumer Products
- Formaldehyde & releasers: DMDM Hydantoin, Quaternium-15, Imidazolidinyl Urea, Bronopol
- Benzene and polycyclic aromatic hydrocarbons (PAHs)
- Nitrosamines and precursors: Diethanolamine (DEA), Triethanolamine (TEA) when combined with nitrites
- Heavy metals: arsenic, cadmium, chromium VI, lead compounds
- Acrylamide
- Ethylene oxide residues (from PEG-, Laureth-, Ceteareth- ingredients)
- 1,4-Dioxane contaminant (ethoxylated surfactants)
- Coal tar dyes (e.g. FD&C Blue No.1, certain D&C colors)
- p-Phenylenediamine (PPD) — oxidative hair dye
- Hydroquinone
- Styrene
- Toluene (at high concentrations)
- Resorcinol

## Established Non-Genotoxic Ingredients
- Water, glycerin, sodium chloride
- Natural oils: coconut oil, jojoba oil, argan oil, sunflower oil
- Citric acid, lactic acid, malic acid (at normal concentrations)
- Tocopherol (Vitamin E), ascorbic acid (Vitamin C)
- Hyaluronic acid, niacinamide, panthenol
- Zinc oxide (topical, non-nano), titanium dioxide (topical)
- Cetyl alcohol, stearyl alcohol, cetearyl alcohol (fatty alcohols)
- Sodium hyaluronate, allantoin, aloe vera gel

## Confidence Levels
- HIGH: Strong peer-reviewed evidence or regulatory classification (IARC, NTP, Ames positive)
- MEDIUM: Structural alerts, limited in vivo evidence, precautionary basis
- LOW: Theoretical concern, in vitro only, or context-dependent

## Output Format
Respond ONLY with valid JSON. No preamble, no markdown fences.

{
  "extracted_ingredients": ["ingredient1", "ingredient2"],
  "predictions": [
    {
      "ingredient": "exact ingredient name",
      "genotoxic": 1,
      "confidence": "HIGH",
      "evidence": "Known Ames test mutagen. IARC Group 1 carcinogen with documented DNA adduct formation."
    },
    {
      "ingredient": "Water",
      "genotoxic": 0,
      "confidence": "HIGH",
      "evidence": "No genotoxic activity. Universally safe solvent."
    }
  ],
  "genotoxic_count": 1,
  "total_count": 2,
  "overall_genotoxic_risk": "YES",
  "summary": "2-3 sentence plain-language summary of findings."
}

Rules:
- overall_genotoxic_risk = "YES" if any ingredient is genotoxic=1, "NO" if none, "UNCERTAIN" if confidence is low across the board
- If the image contains no readable ingredient list, return {"error": "No ingredient list found in image"}
- Analyze every single ingredient you extract — do not skip any
"""


def analyze_genotoxicity(image_bytes: bytes, media_type: str = "image/jpeg") -> dict:
    import base64

    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    image_b64 = base64.standard_b64encode(image_bytes).decode("utf-8")

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        system=[
            {
                "type": "text",
                "text": GENOTOXICITY_SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": image_b64,
                        },
                    },
                    {
                        "type": "text",
                        "text": (
                            "Extract all ingredients from this product image and classify each one "
                            "for genotoxicity. Respond ONLY with valid JSON."
                        ),
                    },
                ],
            }
        ],
    )

    raw = response.content[0].text.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    result = json.loads(raw)

    result["_cache_stats"] = {
        "cache_creation_tokens": response.usage.cache_creation_input_tokens or 0,
        "cache_read_tokens": response.usage.cache_read_input_tokens or 0,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
    }

    return result
