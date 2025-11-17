# server.py
import json
import re
from pathlib import Path
from typing import Optional, List, Dict

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import torch
from transformers import T5TokenizerFast, T5ForConditionalGeneration

# Optional retrieval imports
try:
    from sentence_transformers import SentenceTransformer
    import faiss
    _HAS_RETRIEVAL = True
except Exception:
    _HAS_RETRIEVAL = False

# ---------- CONFIG ----------
MODEL_DIR = Path("./t5_local_model")
FAISS_INDEX = Path("faiss_index.index")
FAISS_META = Path("faiss_metadata.json")
HUMAN_CORRECTIONS_FILE = Path("human_corrections.jsonl")

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
DEFAULT_TOP_K = 3

ALLOWED_ORIGINS = [
    "http://localhost",
    "http://localhost:3000",
    "http://127.0.0.1",
    "http://127.0.0.1:3000",
]

# ---------- APP ----------
app = FastAPI(title="Kid-Activities Generator (Local)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,  # change to ["*"] for quick dev if needed
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# ---------- Load model ----------
if not MODEL_DIR.exists():
    raise RuntimeError(f"Model directory not found: {MODEL_DIR}. Did you train and save the model?")

print(f"[server] Loading T5 model from {MODEL_DIR} onto {DEVICE} ...")
tokenizer = T5TokenizerFast.from_pretrained(str(MODEL_DIR))
model = T5ForConditionalGeneration.from_pretrained(str(MODEL_DIR)).to(DEVICE)
model.eval()
print("[server] Model loaded.")

# ---------- Optional retrieval ----------
use_retrieval = False
if _HAS_RETRIEVAL and FAISS_INDEX.exists() and FAISS_META.exists():
    try:
        print("[server] Loading FAISS index and metadata...")
        index = faiss.read_index(str(FAISS_INDEX))
        meta = [json.loads(line) for line in FAISS_META.open("r", encoding="utf-8")]
        emb_model = SentenceTransformer("all-MiniLM-L6-v2")
        use_retrieval = True
        print(f"[server] FAISS index loaded with {len(meta)} entries.")
    except Exception as e:
        print("[server] Warning: failed to load FAISS or metadata:", e)
        use_retrieval = False
else:
    if not _HAS_RETRIEVAL:
        print("[server] sentence-transformers/faiss not available; retrieval disabled.")
    else:
        print("[server] FAISS files not found; retrieval disabled.")

# ---------- Pydantic models ----------
class GenerateRequest(BaseModel):
    sentence: str
    subject: Optional[str] = "Unknown"
    cls: Optional[str] = "Unknown"
    top_k: Optional[int] = DEFAULT_TOP_K

class GenerateResponse(BaseModel):
    success: bool
    input_sentence: str
    generated: Dict
    retrieval_contexts: Optional[List[Dict]] = None

# ---------- Helpers: retrieval & generation ----------
def retrieve_contexts(query: str, k: int = DEFAULT_TOP_K) -> List[Dict]:
    if not use_retrieval:
        return []
    q_emb = emb_model.encode([query], convert_to_numpy=True)
    D, I = index.search(q_emb, k)
    results = []
    for idx in I[0]:
        if 0 <= idx < len(meta):
            results.append(meta[idx])
    return results

def generate_from_model(prompt: str, max_len: int = 256, num_beams: int = 4) -> str:
    enc = tokenizer(prompt, return_tensors="pt", truncation=True, padding="longest", max_length=512)
    input_ids = enc.input_ids.to(DEVICE)
    attention_mask = enc.attention_mask.to(DEVICE)
    with torch.no_grad():
        out_ids = model.generate(
            input_ids,
            attention_mask=attention_mask,
            max_length=max_len,
            num_beams=num_beams,
            early_stopping=True,
            do_sample=False,
        )
    out = tokenizer.decode(out_ids[0], skip_special_tokens=True)
    return out

# ---------- Rule-based fallback generator ----------
def _find_first_number(s: str):
    m = re.search(r'\d+', s)
    if m:
        try:
            return int(m.group())
        except:
            pass
    nums = {
        'one':1,'two':2,'three':3,'four':4,'five':5,
        'six':6,'seven':7,'eight':8,'nine':9,'ten':10
    }
    for w,n in nums.items():
        if re.search(r'\b'+w+r'\b', s.lower()):
            return n
    return None

def rule_based_generator(sentence: str, subject: str = "Unknown", cls: str = "Unknown"):
    s = sentence.strip()
    n = _find_first_number(s)
    # math
    math_questions = []
    if n is not None:
        if n > 1:
            math_questions.append(f"If there are {n} items and you take away 1, how many are left? ({n} - 1 = ?)")
        math_questions.append(f"If you have {n} things and get 2 more, how many now? ({n} + 2 = ?)")
    else:
        math_questions = [
            "Count the objects in the picture and write the number.",
            "If you see 3 birds and 1 more comes, how many birds now? (3 + 1 = ?)"
        ]
    # evs
    evs_questions_and_story = []
    if any(w in s.lower() for w in ['pond','river','tree','house','school','garden','road','forest','river','pond']):
        evs_questions_and_story.append("Where does this living thing live? (e.g., pond, tree, house)")
    else:
        evs_questions_and_story.append("What is the main idea of this sentence? Tell in your own words.")
    evs_questions_and_story.append("Story idea: A small friend learns something important from this sentence.")
    # english
    english_questions_and_story = [
        "Find one noun (a person, place or thing) in the sentence.",
        "Find one verb (an action word) in the sentence.",
        "Story idea: Make a short 2-line story using one new word from the sentence."
    ]
    # drawing prompt
    first_noun = None
    for tok in re.findall(r"[A-Za-z]+", s):
        t = tok.lower()
        if len(t) > 3 and t not in ('the','this','that','what','there','every'):
            first_noun = tok
            break
    if first_noun:
        drawing_prompt = f"Draw a {first_noun} doing what the sentence says. Color it and add a bright background."
    else:
        drawing_prompt = "Draw a picture that shows the sentence. Use bright colours and add details."
    return {
        "math_questions": math_questions,
        "evs_questions_and_story": evs_questions_and_story,
        "english_questions_and_story": english_questions_and_story,
        "drawing_prompt": drawing_prompt
    }

# ---------- Endpoint: generate ----------
@app.post("/api/generate", response_model=GenerateResponse)
async def api_generate(req: GenerateRequest):
    sentence = (req.sentence or "").strip()
    if not sentence:
        raise HTTPException(status_code=400, detail="Empty sentence provided.")

    retrievals = []
    try:
        if use_retrieval:
            retrievals = retrieve_contexts(sentence, k=req.top_k or DEFAULT_TOP_K)
    except Exception as e:
        print("[server] Retrieval error:", e)
        retrievals = []

    example_json = json.dumps({
        "math_questions": ["If there are 5 apples..."],
        "evs_questions_and_story": ["Where does it live?", "Story idea: ..."],
        "english_questions_and_story": ["Find the noun.", "Short story idea..."],
        "drawing_prompt": "Draw a ..."
    }, ensure_ascii=False)

    if use_retrieval and retrievals:
        ctx_text = " ".join([r.get("sentence", "") for r in retrievals])
        prompt_input = (
            f"You are a helpful teacher for classes 1-3. "
            f"Given the following textbook sentence and short context, return a JSON object ONLY with the keys: "
            f"math_questions (list of short strings), evs_questions_and_story (list), "
            f"english_questions_and_story (list), drawing_prompt (string). "
            f"Example output: {example_json}\n\n"
            f"Context: {ctx_text}\n\nSentence: {sentence}\n\n"
            f"Return JSON only."
        )
    else:
        prompt_input = (
            f"You are a helpful teacher for classes 1-3. "
            f"Given the following textbook sentence, return a JSON object ONLY with the keys: "
            f"math_questions (list of short strings), evs_questions_and_story (list), "
            f"english_questions_and_story (list), drawing_prompt (string). "
            f"Example output: {example_json}\n\n"
            f"Sentence: {sentence}\n\n"
            f"Return JSON only."
        )

    try:
        raw_out = generate_from_model(prompt_input)
    except Exception as e:
        print("[server] Generation failed:", e)
        fallback = rule_based_generator(sentence, req.subject, req.cls)
        return GenerateResponse(success=True, input_sentence=sentence, generated=fallback, retrieval_contexts=retrievals or None)

    parsed = None
    try:
        parsed = json.loads(raw_out)
        if not all(k in parsed for k in ("math_questions","evs_questions_and_story","english_questions_and_story","drawing_prompt")):
            print("[server] Model output missing expected keys; will attempt extraction. Raw:", raw_out)
            parsed = None
    except Exception:
        parsed = None

    if parsed is None:
        m = re.search(r'\{.*\}', raw_out, flags=re.DOTALL)
        if m:
            try:
                candidate = json.loads(m.group(0))
                if all(k in candidate for k in ("math_questions","evs_questions_and_story","english_questions_and_story","drawing_prompt")):
                    parsed = candidate
            except Exception:
                parsed = None

    if parsed is None:
        print("[server] Falling back to rule_based_generator for sentence:", sentence)
        parsed = rule_based_generator(sentence, req.subject, req.cls)

    return GenerateResponse(success=True, input_sentence=sentence, generated=parsed, retrieval_contexts=retrievals or None)

# ---------- Endpoint: save correction ----------
@app.post("/api/save_correction")
async def save_correction(request: Request):
    try:
        payload = await request.json()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON body: {e}")

    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Payload must be a JSON object.")

    try:
        HUMAN_CORRECTIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with HUMAN_CORRECTIONS_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False) + "\n")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to write correction: {e}")

    return {"status": "ok", "saved_to": str(HUMAN_CORRECTIONS_FILE)}

# ---------- Endpoint: health ----------
@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "device": DEVICE,
        "model_dir": str(MODEL_DIR),
        "retrieval_enabled": use_retrieval,
        "faiss_exists": FAISS_INDEX.exists(),
        "corrections_file": str(HUMAN_CORRECTIONS_FILE),
    }

# ---------- Run with uvicorn ----------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, log_level="info")
