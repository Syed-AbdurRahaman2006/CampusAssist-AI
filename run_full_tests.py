"""Full test suite - Retrieval (30 questions) and Generative (20 questions)."""
import requests
import json
import sys

BASE = "http://127.0.0.1:8001"

# ── Auth ──────────────────────────────────────────────────────────────
r = requests.post(f"{BASE}/auth/login", json={"email": "qatest_20261127103732@testcampus.edu", "password": "TestPass123!"})
if r.status_code != 200:
    # Register fresh test user
    r = requests.post(f"{BASE}/auth/register", json={"email": "finaltest@testcampus.edu", "password": "TestFinal123!", "full_name": "Final Tester"})
    r = requests.post(f"{BASE}/auth/login", json={"email": "finaltest@testcampus.edu", "password": "TestFinal123!"})

TOKEN = r.json()["access_token"]
H = {"Authorization": f"Bearer {TOKEN}"}
print(f"[AUTH] Token obtained")

# ══════════════════════════════════════════════════════════════════════
# PART A: RETRIEVAL TESTS (30 questions)
# ══════════════════════════════════════════════════════════════════════
print("\n" + "="*70)
print("PART A — RETRIEVAL TESTS (30 questions)")
print("="*70)

# 20 direct FAQ questions (should match and return stored answer)
direct_questions = [
    ("What are the library hours?",               "library"),
    ("How do I register for courses?",            "registration"),
    ("What are the admission requirements?",       "admissions"),
    ("How do I get my student ID card?",           "student ID"),
    ("What is the attendance requirement?",        "attendance"),
    ("How do I apply for scholarships?",           "scholarships"),
    ("What are the hostel fees?",                  "hostel"),
    ("How many books can I borrow?",               "library"),
    ("When are the exams?",                        "exams"),
    ("How do I check my results?",                 "results"),
    ("What is GPA?",                               "results"),
    ("Does the college provide transportation?",   "transport"),
    ("Does the college have a placement cell?",    "placements"),
    ("How do I apply for hostel accommodation?",   "hostel"),
    ("What is the passing grade?",                 "exams"),
    ("How do I drop a course?",                    "registration"),
    ("What documents are required for admission?","admissions"),
    ("How do I get my degree certificate?",        "certificates"),
    ("What is a bonafide certificate?",            "certificates"),
    ("Is there counseling support available?",     "student support"),
]

# 5 differently-worded questions
paraphrase_questions = [
    ("What time does the library open and close?",   "library"),
    ("How can I sign up for classes?",               "registration"),
    ("I want to join the hostel, what do I do?",     "hostel"),
    ("How do I check how many days I attended?",     "attendance"),
    ("What score do I need to pass?",                "exams"),
]

# 5 unrelated questions (should NOT match, return fallback)
unrelated_questions = [
    ("What is the capital of France?",   "unrelated"),
    ("How do I bake a chocolate cake?",  "unrelated"),
    ("Who won the FIFA World Cup?",       "unrelated"),
    ("How do I fix a flat tyre?",         "unrelated"),
    ("What is the speed of light?",       "unrelated"),
]

all_retrieval = [("DIRECT",    direct_questions),
                 ("PARAPHRASE", paraphrase_questions),
                 ("UNRELATED",  unrelated_questions)]

retrieval_results = []

for group_name, group in all_retrieval:
    print(f"\n--- {group_name} ---")
    for question, topic in group:
        r = requests.post(f"{BASE}/chat/retrieval", headers=H,
                          json={"question": question})
        d = r.json()
        matched   = d.get("matched_faq") is not None
        source    = d.get("source", "?")
        conf      = d.get("confidence", 0)
        answer    = d.get("answer", "")[:90]
        is_fallback = source == "fallback"
        is_generic  = "don't have verified" in answer.lower() or "contact your college" in answer.lower()

        if group_name == "UNRELATED":
            # Expect fallback
            status = "PASS" if is_fallback else "FAIL"
        else:
            # Expect real stored answer
            status = "PASS" if (not is_fallback and not is_generic) else "FAIL"

        mark = "[PASS]" if status == "PASS" else "[FAIL]"
        print(f"  {mark} Q: {question[:55]:<55} conf:{conf:.2f} src:{source}")
        if status == "FAIL" and group_name != "UNRELATED":
            print(f"       A: {answer}")

        retrieval_results.append({
            "group": group_name, "question": question, "topic": topic,
            "status": status, "source": source, "confidence": conf,
            "matched": matched, "answer_preview": answer
        })

passed = sum(1 for x in retrieval_results if x["status"] == "PASS")
failed = sum(1 for x in retrieval_results if x["status"] == "FAIL")
print(f"\nRetrieval summary: {passed}/30 passed, {failed} failed")

# ══════════════════════════════════════════════════════════════════════
# PART B: GENERATIVE TESTS (20 questions not in training set)
# ══════════════════════════════════════════════════════════════════════
print("\n" + "="*70)
print("PART B — GENERATIVE TESTS (20 unseen questions)")
print("="*70)

gen_questions = [
    "How can I apply for a scholarship?",
    "How do I get a student ID?",
    "When is tuition due?",
    "How can I register for courses?",
    "Where can I get campus transport information?",
    "What academic programs are available?",
    "How do I access the student portal?",
    "What is the exam schedule?",
    "How do I contact a professor?",
    "Where is the campus bookstore?",
    "What is the library borrowing policy?",
    "How do I appeal a grade?",
    "What sports facilities exist on campus?",
    "How do I withdraw from a course?",
    "What support is available for international students?",
    "How do I find my classroom?",
    "What is the campus Wi-Fi password?",
    "How do I reserve a study room?",
    "What happens if I miss an exam?",
    "How do I get a transcript?",
]

print("\n[NOTE] Loading SMU fine-tuned model (first call loads from disk)...")

gen_results = []
for i, question in enumerate(gen_questions):
    r = requests.post(f"{BASE}/chat/generative", headers=H,
                      json={"question": question}, timeout=120)
    if r.status_code != 200:
        print(f"  [ERR] Q{i+1}: HTTP {r.status_code}: {r.text[:60]}")
        gen_results.append({"q": question, "answer": None, "error": r.text[:60], "time_ms": 0})
        continue
    d = r.json()
    answer   = d.get("answer", "") or ""
    model_ds = d.get("model_dataset", "")
    time_ms  = d.get("response_time_ms", 0)

    # Relevance heuristics
    answer_words = set(answer.lower().split())
    # Check if answer contains academic/campus vocabulary
    academic_vocab = {"university", "student", "course", "academic", "campus",
                      "faculty", "program", "registration", "fee", "library",
                      "exam", "grade", "scholarship", "advisor", "semester",
                      "department", "tuition", "enroll", "credit", "transcript"}
    relevance = len(answer_words & academic_vocab)
    is_relevant = relevance >= 2 and len(answer.strip()) > 10
    is_smu = "Saint Mary" in model_ds or "SMU" in model_ds

    status = "RELEVANT" if is_relevant else "POOR"
    print(f"  [{status}] Q{i+1}: {question[:55]:<55} {time_ms}ms")
    print(f"           A: {answer[:100]}")

    gen_results.append({
        "q": question, "answer": answer, "time_ms": time_ms,
        "relevance_score": relevance, "status": status,
        "model_dataset": model_ds, "smu_dataset": is_smu
    })

relevant_count = sum(1 for x in gen_results if x.get("status") == "RELEVANT")
poor_count     = sum(1 for x in gen_results if x.get("status") == "POOR")
smu_ok         = all(x.get("smu_dataset", False) for x in gen_results if x.get("answer"))

print(f"\nGenerative summary: {relevant_count} relevant, {poor_count} poor quality")
print(f"SMU dataset label correct: {smu_ok}")

# ══════════════════════════════════════════════════════════════════════
# PART C: MODEL STATUS
# ══════════════════════════════════════════════════════════════════════
print("\n" + "="*70)
print("PART C — MODEL STATUS")
print("="*70)
r = requests.get(f"{BASE}/models/status")
d = r.json()
print(f"Backend: {d['backend_status']}")
print(f"Retrieval available: {d['retrieval_available']}")
print(f"Generative available: {d['generative_available']}")
print(f"Generative model loaded: {d['generative_model_loaded']}")
print(f"Model name: {d['generative_model_name']}")
print(f"Checkpoint: {d['generative_checkpoint']}")
print(f"FAQ count: {d['faq_count']}")

# ══════════════════════════════════════════════════════════════════════
# PART D: CONVERSATION PERSISTENCE
# ══════════════════════════════════════════════════════════════════════
print("\n" + "="*70)
print("PART D — CONVERSATION HISTORY")
print("="*70)

# Create conversation
r = requests.post(f"{BASE}/conversations", headers=H,
                  json={"title": "Test Conv", "mode": "retrieval"})
conv_id = r.json()["id"]
print(f"Created conversation: {conv_id}")

# Send message
r = requests.post(f"{BASE}/conversations/{conv_id}/messages", headers=H,
                  json={"question": "What are the library hours?"})
assert r.status_code == 200, f"Message failed: {r.text}"
msg = r.json()
print(f"User message saved: {msg['user_message']['content'][:40]}")
answer_data = msg["assistant_message"].get("data", {})
print(f"Bot answer: {answer_data.get('answer','')[:60]}...")
print(f"Source: {answer_data.get('source','?')}")

# Retrieve conversation
r = requests.get(f"{BASE}/conversations/{conv_id}", headers=H)
detail = r.json()
print(f"Conversation messages: {len(detail['messages'])}")

# Cleanup
requests.delete(f"{BASE}/conversations/{conv_id}", headers=H)
print("Conversation cleaned up")

# ══════════════════════════════════════════════════════════════════════
# SAMPLE ANSWERS (evidence)
# ══════════════════════════════════════════════════════════════════════
print("\n" + "="*70)
print("SAMPLE RETRIEVAL ANSWERS (evidence)")
print("="*70)
sample_qs = ["What are the library hours?", "How do I register for courses?",
             "What are the admission requirements?", "What is the attendance requirement?"]
for q in sample_qs:
    r = requests.post(f"{BASE}/chat/retrieval", headers=H, json={"question": q})
    d = r.json()
    print(f"\nQ: {q}")
    print(f"Matched FAQ: {d.get('matched_faq','none')}")
    print(f"Confidence: {d.get('confidence',0):.4f}")
    print(f"Answer: {d.get('answer','')[:120]}")
