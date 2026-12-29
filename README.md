# KUMAL AI X — Android paper-trading research platform

This repository builds an Android APK and includes a Python research backend. It is designed for **paper trading only** with a virtual €500 starting balance. It does not connect to an exchange, place real orders, promise profits, or provide trained frontier AI. The multi-agent system is transparent, deterministic/rule-based research logic that can be tested and extended.

## Build the APK using only your Android phone
1. Sign in at https://github.com and create a repository named `KUMAL-AI-X`.
2. On the repository page choose **Add file → Upload files**. Upload the contents of this ZIP (not the outer ZIP itself). If GitHub mobile hides this option, open Chrome menu ⋮ and enable **Desktop site**.
3. Commit the files to the `main` branch.
4. Open **Actions → Build KUMAL AI X APK → Run workflow**.
5. When complete, open the workflow run, scroll to **Artifacts**, and download `KUMAL-AI-X-debug-apk`.
6. Extract the downloaded ZIP and tap `app-debug.apk`. Android may ask you to allow Chrome or Files to install unknown apps; only allow this for the APK you built from your own repository.

## Run backend tests (optional)
From `backend/`: `python -m pip install -r requirements.txt && pytest`
Run API locally: `uvicorn app.main:app --host 0.0.0.0 --port 8000`

## Architecture
- Android: Jetpack Compose dashboard, local paper portfolio, transparent agent votes, risk governor, trade journal, pause/resume.
- Backend: FastAPI research API, separate strategy agents (trend, momentum, mean reversion, volatility, risk), consensus engine, position sizing, fee/slippage simulation, backtest endpoint, tests.
- GitHub Actions: builds APK and runs backend tests.

## Risk and limitations
- Prices are simulated demonstration data, not live quotes.
- Agents are explainable rule-based models, not machine-learning models trained on market data.
- Backtests and paper fills are educational simulations; they do not predict future results.
- No exchange credentials or live-trading switch are included. Do not add real funds or API keys to this project.
