import os
import requests
import streamlit as st

BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:8000")

RISK_COLORS = {
    "HIGH": "#E53935",
    "MEDIUM": "#FB8C00",
    "LOW": "#FDD835",
    "MINIMAL": "#43A047",
}
RISK_BG = {
    "HIGH": "#FFEBEE",
    "MEDIUM": "#FFF3E0",
    "LOW": "#FFFDE7",
    "MINIMAL": "#E8F5E9",
}
RISK_EMOJI = {
    "HIGH": "🔴",
    "MEDIUM": "🟠",
    "LOW": "🟡",
    "MINIMAL": "🟢",
}
CONFIDENCE_EMOJI = {"HIGH": "●", "MEDIUM": "◑", "LOW": "○"}

EXAMPLE_INGREDIENTS = (
    "Water, Sodium Laureth Sulfate, Cocamide DEA, DMDM Hydantoin, "
    "Fragrance, Methylparaben, Propylparaben, Tetrasodium EDTA, Citric Acid"
)

st.set_page_config(page_title="SafeScan", page_icon="🔬", layout="wide")

st.markdown(
    """
    <style>
    .risk-badge {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        border-radius: 1rem;
        font-weight: 700;
        font-size: 0.9rem;
    }
    .section-header {
        font-size: 1.1rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Header ────────────────────────────────────────────────────────────────────
st.title("🔬 SafeScan")
st.markdown("**Consumer Product Safety Analyzer** — Powered by Claude")
st.divider()

tab_carcinogen, tab_genotox = st.tabs(["🧪 발암성 분석", "🧬 유전독성 스캐너"])

# ═════════════════════════════════════════════════════════════════════════════
# TAB 1 — Carcinogenicity (original feature)
# ═════════════════════════════════════════════════════════════════════════════
with tab_carcinogen:
    st.markdown("성분 목록을 붙여 넣으면 각 성분의 **발암 위험도**를 분석합니다.")
    st.divider()

    col_input, col_guide = st.columns([3, 1])

    with col_input:
        product_name = st.text_input(
            "Product name (optional)",
            placeholder="e.g., Daily Moisturizing Shampoo",
        )
        ingredients_input = st.text_area(
            "Ingredient list",
            height=160,
            placeholder="Water, Sodium Lauryl Sulfate, Cocamide DEA, Fragrance...",
        )
        col_btn, col_ex = st.columns([1, 2])
        with col_btn:
            analyze_clicked = st.button(
                "🔍 Analyze", type="primary", use_container_width=True
            )
        with col_ex:
            if st.button("Load example", use_container_width=True):
                st.session_state["example_loaded"] = True

        if st.session_state.get("example_loaded"):
            st.info(f"**Example:** {EXAMPLE_INGREDIENTS}")

    with col_guide:
        st.markdown("#### How to use")
        st.markdown(
            """
1. Find the ingredient list on your product label
2. Copy and paste it into the box
3. Click **Analyze**
4. Review the safety report

#### Risk levels
🔴 **HIGH** — Known carcinogen
🟠 **MEDIUM** — Probable concern
🟡 **LOW** — Possible concern
🟢 **MINIMAL** — No significant risk
"""
        )

    st.divider()

    active_ingredients = (
        EXAMPLE_INGREDIENTS
        if st.session_state.get("example_loaded") and not ingredients_input.strip()
        else ingredients_input.strip()
    )

    if analyze_clicked and active_ingredients:
        with st.spinner("Analyzing ingredients with Claude…"):
            try:
                resp = requests.post(
                    f"{BACKEND_URL}/analyze",
                    json={"ingredients": active_ingredients, "product_name": product_name},
                    timeout=60,
                )
                resp.raise_for_status()
                data = resp.json()
            except requests.exceptions.ConnectionError:
                st.error(
                    "❌ Cannot connect to backend. "
                    "Start the API server: `uvicorn backend.main:app --reload`"
                )
                st.stop()
            except Exception as exc:
                st.error(f"❌ Error: {exc}")
                st.stop()

        overall = data.get("overall_risk", "UNKNOWN")
        color = RISK_COLORS.get(overall, "#9E9E9E")
        bg = RISK_BG.get(overall, "#F5F5F5")
        emoji = RISK_EMOJI.get(overall, "⚪")
        flagged = data.get("flagged_count", 0)
        total = data.get("total_count", 0)

        st.markdown(
            f"""
            <div style="background:{bg}; border-left:5px solid {color};
                        padding:1rem 1.2rem; border-radius:0.5rem; margin-bottom:1rem">
                <div style="font-size:1.5rem; font-weight:700; color:{color}">
                    {emoji} Overall Risk: {overall}
                </div>
                <div style="margin-top:0.4rem; font-size:0.95rem">
                    {data.get("summary", "")}
                </div>
                <div style="margin-top:0.6rem; font-size:0.85rem; color:#555">
                    {flagged} of {total} ingredients flagged for concern
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        concerns = data.get("key_concerns", [])
        if concerns:
            st.markdown("### ⚠️ Key Concerns")
            for c in concerns:
                st.warning(c)

        recommendation = data.get("recommendation", "")
        if recommendation:
            st.info(f"💡 **Recommendation:** {recommendation}")

        st.markdown("### 🧪 Ingredient-by-Ingredient Analysis")

        ingredients_list = data.get("ingredients_analyzed", [])
        order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2, "MINIMAL": 3}
        ingredients_sorted = sorted(
            ingredients_list,
            key=lambda x: order.get(x.get("risk_level", "MINIMAL"), 3),
        )

        for ing in ingredients_sorted:
            risk = ing.get("risk_level", "MINIMAL")
            clr = RISK_COLORS.get(risk, "#9E9E9E")
            em = RISK_EMOJI.get(risk, "⚪")
            expanded = risk in ("HIGH", "MEDIUM")

            with st.expander(f"{em} **{ing['name']}** — {risk}", expanded=expanded):
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown(f"**Classification:** {ing.get('classification', 'N/A')}")
                    st.markdown(f"**Concern:** {ing.get('concern', 'None identified')}")
                with c2:
                    alt = ing.get("safer_alternative", "N/A")
                    if alt and alt != "N/A":
                        st.markdown(f"**Safer alternative:** ✅ {alt}")
                    else:
                        st.markdown("**Safer alternative:** N/A")

        stats = data.get("_cache_stats", {})
        if stats:
            with st.expander("ℹ️ API usage stats"):
                s1, s2, s3, s4 = st.columns(4)
                s1.metric("Input tokens", stats.get("input_tokens", 0))
                s2.metric("Output tokens", stats.get("output_tokens", 0))
                s3.metric("Cache written", stats.get("cache_creation_tokens", 0))
                s4.metric("Cache read", stats.get("cache_read_tokens", 0))
                if stats.get("cache_read_tokens", 0) > 0:
                    st.success("✅ Prompt cache hit — faster & cheaper response")

    elif analyze_clicked and not active_ingredients:
        st.warning("Please paste an ingredient list first.")

# ═════════════════════════════════════════════════════════════════════════════
# TAB 2 — Genotoxicity Scanner (new feature)
# ═════════════════════════════════════════════════════════════════════════════
with tab_genotox:
    st.markdown(
        "제품 라벨 사진을 업로드하면 Claude가 성분을 자동 추출하고 "
        "각 성분의 **유전독성(genotoxicity)** 여부를 이진 분류합니다."
    )
    st.divider()

    col_upload, col_info = st.columns([3, 1])

    with col_upload:
        uploaded_file = st.file_uploader(
            "제품 라벨 또는 성분표 사진 업로드",
            type=["jpg", "jpeg", "png", "webp"],
            help="성분 목록이 잘 보이는 사진일수록 정확합니다.",
        )

        if uploaded_file is not None:
            st.image(uploaded_file, caption="업로드된 이미지", use_container_width=True)

        scan_clicked = st.button(
            "🧬 유전독성 분석", type="primary", use_container_width=False,
            disabled=(uploaded_file is None),
        )

    with col_info:
        st.markdown("#### 분석 결과 설명")
        st.markdown(
            """
**🔴 유전독성 있음 (1)**
DNA 손상, 돌연변이 유발, 염색체 이상 등 근거가 있는 성분

**🟢 유전독성 없음 (0)**
현재까지 유전독성 증거가 없는 성분

**신뢰도**
● 높음 — 규제 분류 또는 다수 연구
◑ 중간 — 구조적 경보 또는 제한적 증거
○ 낮음 — 이론적 우려 또는 in vitro만 존재
"""
        )

    st.divider()

    if scan_clicked and uploaded_file is not None:
        with st.spinner("사진에서 성분을 추출하고 유전독성을 분석하는 중…"):
            try:
                uploaded_file.seek(0)
                resp = requests.post(
                    f"{BACKEND_URL}/genotoxicity",
                    files={"file": (uploaded_file.name, uploaded_file.read(), uploaded_file.type)},
                    timeout=90,
                )
                resp.raise_for_status()
                gdata = resp.json()
            except requests.exceptions.ConnectionError:
                st.error(
                    "❌ 백엔드에 연결할 수 없습니다. "
                    "`uvicorn backend.main:app --reload` 로 서버를 실행해 주세요."
                )
                st.stop()
            except Exception as exc:
                st.error(f"❌ 오류: {exc}")
                st.stop()

        if "error" in gdata:
            st.error(f"❌ {gdata['error']}")
            st.stop()

        # ── Overall banner ────────────────────────────────────────────────
        overall_risk = gdata.get("overall_genotoxic_risk", "UNCERTAIN")
        gtox_count = gdata.get("genotoxic_count", 0)
        total_count = gdata.get("total_count", 0)

        banner_color = {"YES": "#E53935", "NO": "#43A047", "UNCERTAIN": "#FB8C00"}.get(overall_risk, "#9E9E9E")
        banner_bg    = {"YES": "#FFEBEE", "NO": "#E8F5E9",  "UNCERTAIN": "#FFF3E0"}.get(overall_risk, "#F5F5F5")
        banner_label = {"YES": "유전독성 성분 포함", "NO": "유전독성 성분 없음", "UNCERTAIN": "불확실"}.get(overall_risk, "알 수 없음")
        banner_emoji = {"YES": "🔴", "NO": "🟢", "UNCERTAIN": "🟠"}.get(overall_risk, "⚪")

        st.markdown(
            f"""
            <div style="background:{banner_bg}; border-left:5px solid {banner_color};
                        padding:1rem 1.2rem; border-radius:0.5rem; margin-bottom:1rem">
                <div style="font-size:1.5rem; font-weight:700; color:{banner_color}">
                    {banner_emoji} 종합 판정: {banner_label}
                </div>
                <div style="margin-top:0.4rem; font-size:0.95rem">
                    {gdata.get("summary", "")}
                </div>
                <div style="margin-top:0.6rem; font-size:0.85rem; color:#555">
                    전체 {total_count}개 성분 중 {gtox_count}개에서 유전독성 검출
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # ── Extracted ingredients list ────────────────────────────────────
        with st.expander("📋 추출된 성분 목록 전체 보기", expanded=False):
            extracted = gdata.get("extracted_ingredients", [])
            st.write(", ".join(extracted) if extracted else "성분을 추출하지 못했습니다.")

        # ── Per-ingredient results ────────────────────────────────────────
        st.markdown("### 🧬 성분별 유전독성 판정")

        predictions = gdata.get("predictions", [])
        # Sort: genotoxic first, then by confidence HIGH > MEDIUM > LOW
        conf_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
        predictions_sorted = sorted(
            predictions,
            key=lambda x: (
                0 if x.get("genotoxic") == 1 else 1,
                conf_order.get(x.get("confidence", "LOW"), 2),
            ),
        )

        for pred in predictions_sorted:
            is_toxic = pred.get("genotoxic") == 1
            label = "유전독성 **있음**" if is_toxic else "유전독성 **없음**"
            icon = "🔴" if is_toxic else "🟢"
            conf = pred.get("confidence", "LOW")
            conf_dot = CONFIDENCE_EMOJI.get(conf, "○")
            expanded = is_toxic

            with st.expander(
                f"{icon} **{pred['ingredient']}** — {label}  {conf_dot} {conf}",
                expanded=expanded,
            ):
                col_a, col_b = st.columns([1, 1])
                with col_a:
                    result_str = "**1 (양성 — 유전독성 있음)**" if is_toxic else "**0 (음성 — 유전독성 없음)**"
                    st.markdown(f"**예측 결과:** {result_str}")
                    st.markdown(f"**신뢰도:** {conf_dot} {conf}")
                with col_b:
                    st.markdown(f"**근거:** {pred.get('evidence', 'N/A')}")

        # ── API stats ─────────────────────────────────────────────────────
        stats = gdata.get("_cache_stats", {})
        if stats:
            with st.expander("ℹ️ API 사용 통계"):
                s1, s2, s3, s4 = st.columns(4)
                s1.metric("입력 토큰", stats.get("input_tokens", 0))
                s2.metric("출력 토큰", stats.get("output_tokens", 0))
                s3.metric("캐시 생성", stats.get("cache_creation_tokens", 0))
                s4.metric("캐시 읽기", stats.get("cache_read_tokens", 0))
                if stats.get("cache_read_tokens", 0) > 0:
                    st.success("✅ 프롬프트 캐시 적중 — 더 빠르고 저렴한 응답")

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.caption(
    "⚠️ SafeScan은 정보 제공 목적으로만 사용되며 의학적 진단을 대체하지 않습니다. "
    "개인 건강 상담은 전문 의료인에게 문의하세요. "
    "위험도 평가는 공개된 과학 문헌 및 규제 분류에 기반합니다."
)
