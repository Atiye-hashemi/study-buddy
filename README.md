# 🚀 Study Buddy: Nitro Flash
An AI-powered learning assistant designed for children, featuring a "Clue Ladder" system to encourage critical thinking.

## ✨ Features
- **Nitro Scan:** Processes large PDFs using targeted context windows.
- **Kid-Friendly Fuzzy Matching:** Accepts typos (e.g., "6 month") while enforcing factual accuracy.
- **Hybrid Search:** Prioritizes a local JSON database before falling back to Gemini 2.0 Flash.

## 🛠️ Setup
1. Clone the repo.
2. Install requirements: `pip install -r requirements.txt`
3. Add your `GEMINI_API_KEY` to a `.env` file.
4. Run: `streamlit run app.py`