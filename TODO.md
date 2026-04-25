# SafeScan — Build Checklist

## Setup
- [x] Create `.env` from example: `cp .env.example .env`
- [x] Add API key to `.env`: `ANTHROPIC_API_KEY=sk-ant-...`
- [x] Install dependencies: `pip3 install -r requirements.txt`

## Run
- [ ] Start backend: `uvicorn backend.main:app --reload`
- [ ] Verify health: open `http://localhost:8000/health` → `{"status":"ok"}`
- [ ] Start frontend (new terminal): `streamlit run frontend/app.py`
- [ ] Open `http://localhost:8501` in browser

## Test
- [ ] Click "Load example" → hit Analyze → confirm results render
- [ ] Paste real product ingredient list → verify risk levels make sense
- [ ] Run same ingredients twice → confirm "Cache read" tokens > 0 on second run
- [ ] Test empty input → confirm warning shown (no crash)
- [ ] Test single ingredient → confirm valid response
- [ ] Test long list (20+ ingredients) → confirm all parsed

## Polish
- [ ] HIGH and MEDIUM ingredient cards auto-expand
- [ ] Risk colors render correctly (red/orange/yellow/green)
- [ ] Overall risk banner displays correctly
- [ ] Key concerns and recommendation sections visible
- [ ] API usage stats panel collapsible at bottom
