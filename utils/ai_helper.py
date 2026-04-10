import os
import json
import re
from google import genai
from thefuzz import fuzz, process
from dotenv import load_dotenv

load_dotenv()
DATASET_PATH = os.path.join("data", "clues_dataset.json")

def get_nitro_clue(question, attempt, lesson_text):
    os.makedirs("data", exist_ok=True)
    
    # 1. ATTEMPT TO LOAD JSON
    bank = []
    if os.path.exists(DATASET_PATH):
        try:
            with open(DATASET_PATH, "r", encoding='utf-8') as f:
                bank = json.load(f)
                print(f"DEBUG: Successfully loaded {len(bank)} questions from JSON.")
        except Exception as e:
            print(f"DEBUG: JSON LOAD ERROR: {e}")
            bank = []

    # 2. MATCH AGAINST YOUR JSON (PRIORITY)
    if bank:
        questions_in_bank = [item.get('question', '') for item in bank]
        best_match, score = process.extractOne(question, questions_in_bank, scorer=fuzz.token_sort_ratio)
        
        if score > 80:
            print(f"DEBUG: Match found! {best_match} (Score: {score})")
            for item in bank:
                if item.get('question') == best_match:
                    clues = item.get('clues', [])
                    idx = max(0, min(attempt-1, len(clues)-1))
                    return clues[idx] + " 🛰️ (Local Database)"

    # 3. GEMINI FALLBACK (Only if JSON fails)
    print("DEBUG: No match in JSON. Calling Gemini API...")
    try:
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        prompt = f"Using text: {lesson_text[:5000]}, find answer for '{question}' and 7 clues. Return ONLY JSON: {{\"question\": \"{question}\", \"clues\": [\"1\",\"2\",\"3\",\"4\",\"5\",\"6\",\"7\"], \"answer\": \"...\"}}"
        response = client.models.generate_content(model="gemini-2.0-flash", contents=[prompt])
        
        match = re.search(r'\{.*\}', response.text, re.DOTALL)
        if match:
            data = json.loads(match.group(0))
            return data['clues'][max(0, min(attempt-1, 6))] + " ☁️ (Live Scan)"
            
    except Exception as e:
        if "429" in str(e):
            return "⚠️ API LIMIT REACHED. Ask a question from the PDF or wait 60s! 🧊"
        return "⚠️ Connection Error."

def verify_answer_from_bank(question, user_guess):
    """
    KID-FRIENDLY VERIFICATION: 
    Accepts small spelling mistakes and plural/singular differences 
    but keeps numbers strict.
    """
    if not os.path.exists(DATASET_PATH):
        return "Database missing!"

    with open(DATASET_PATH, "r", encoding='utf-8') as f:
        bank = json.load(f)
        
    questions = [item.get('question', '') for item in bank]
    best_match, score = process.extractOne(question, questions, scorer=fuzz.token_sort_ratio)

    if score > 75:
        for item in bank:
            if item.get('question') == best_match:
                ans = item.get('answer', '')
                
                if user_guess == "REVEAL_SECRET": return ans
                
                # 1. CHECK NUMBERS FIRST (Keep this strict)
                numbers_in_ans = re.findall(r'\d+', ans)
                numbers_in_guess = re.findall(r'\d+', user_guess)
                
                if numbers_in_ans and numbers_in_ans != numbers_in_guess:
                    return "🛰️ The number seems wrong! Try again."

                # 2. FLEXIBLE SPELLING CHECK
                # token_set_ratio is great for "6 month" vs "6 months"
                # We lower the score to 75-80 to allow for children's typos
                match_score = fuzz.token_set_ratio(user_guess.lower(), ans.lower())
                
                if match_score > 75:
                    return "🌟 CORRECT!"
    
    return "Not quite! Try another clue."