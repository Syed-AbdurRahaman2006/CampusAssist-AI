"""
STRICT evaluation on independent test questions.
Compare all three checkpoints: Original Cornell, Stage 2, Stage 3.
"""

import json
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

# Load test questions
with open("datasets/campus_test_independent.json") as f:
    test_questions = json.load(f)

print(f"Loaded {len(test_questions)} independent test questions")

GENERATION_CONFIG = {
    "max_new_tokens": 50,
    "do_sample": True,
    "top_k": 50,
    "top_p": 0.95,
    "temperature": 0.7,
    "pad_token_id": 50256,
    "eos_token_id": 50256,
    "repetition_penalty": 1.2,
    "no_repeat_ngram_size": 3,
}


def load_checkpoint(path, name):
    print(f"\nLoading {name}...")
    base = AutoModelForCausalLM.from_pretrained(
        "microsoft/DialoGPT-small",
        device_map="auto",
        torch_dtype=torch.float16,
        low_cpu_mem_usage=True
    )
    model = PeftModel.from_pretrained(base, path)
    model.eval()
    tokenizer = AutoTokenizer.from_pretrained(path)
    tokenizer.pad_token = tokenizer.eos_token
    return model, tokenizer


def generate(model, tokenizer, question, device="cuda"):
    text = question + tokenizer.eos_token
    inputs = tokenizer.encode(text, return_tensors="pt").to(device)
    attention_mask = torch.ones_like(inputs)
    
    with torch.no_grad():
        outputs = model.generate(
            inputs,
            attention_mask=attention_mask,
            **GENERATION_CONFIG
        )
    
    full = tokenizer.decode(outputs[0], skip_special_tokens=True)
    answer = full[len(question):].strip()
    return answer


def strict_evaluate(answer, question):
    """
    Strict relevance check.
    Returns True only if answer is genuinely campus-relevant and appropriate.
    """
    answer_lower = answer.lower()
    
    # Must have campus terms
    campus_terms = [
        "course", "student", "register", "academic", "campus", "schedule",
        "portal", "advisor", "semester", "transcript", "gpa", "credit",
        "major", "degree", "enroll", "university", "college", "exam",
        "prerequisite", "accommodation", "probation", "withdrawal", "registrar",
        "dean", "department", "instructor", "faculty", "graduation"
    ]
    
    # Reject if movie/conversational
    reject_terms = [
        "guy", "girl", "dude", "yeah", "gonna", "wanna", "gotta",
        "love", "hate", "kill", "die", "dead", "movie"
    ]
    
    has_campus = any(term in answer_lower for term in campus_terms)
    has_reject = any(term in answer_lower for term in reject_terms)
    
    # Empty or too short
    if len(answer.split()) < 5:
        return False
    
    # Has rejection terms
    if has_reject:
        return False
    
    # Must have campus terms
    if not has_campus:
        return False
    
    # Check if it's actually answering vs just rambling
    # Look for question-like responses (not answering)
    question_count = answer.count("?")
    if question_count >= 2:  # Too many questions
        return False
    
    return True


# Evaluate all checkpoints
checkpoints = [
    ("models/cornell_lora_v3/best_checkpoint", "Original (Cornell)"),
    ("models/campus_lora_stage2/best_checkpoint", "Stage 2"),
    ("models/campus_lora_stage3/best_checkpoint", "Stage 3"),
]

results = {}

for checkpoint_path, name in checkpoints:
    print(f"\n{'='*70}")
    print(f"EVALUATING: {name}")
    print(f"{'='*70}")
    
    model, tokenizer = load_checkpoint(checkpoint_path, name)
    
    relevant_count = 0
    responses = []
    
    for i, question in enumerate(test_questions, 1):
        if i <= 5 or i % 10 == 0 or i >= len(test_questions) - 2:
            print(f"[{i}/{len(test_questions)}] {question}")
        
        answer = generate(model, tokenizer, question)
        is_relevant = strict_evaluate(answer, question)
        
        if is_relevant:
            relevant_count += 1
        
        responses.append({
            "question": question,
            "answer": answer,
            "relevant": is_relevant
        })
        
        if i <= 5 or i % 10 == 0 or i >= len(test_questions) - 2:
            status = "✓ RELEVANT" if is_relevant else "✗ NOT RELEVANT"
            print(f"    A: {answer[:80]}...")
            print(f"    {status}\n")
    
    relevance_rate = (relevant_count / len(test_questions)) * 100
    
    print(f"\n{'='*70}")
    print(f"RESULTS: {name}")
    print(f"{'='*70}")
    print(f"Relevant: {relevant_count}/{len(test_questions)}")
    print(f"Relevance Rate: {relevance_rate:.1f}%")
    
    results[name] = {
        "relevant_count": relevant_count,
        "total": len(test_questions),
        "relevance_rate": relevance_rate,
        "responses": responses
    }

# Save results
with open("evaluation_strict_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

# Final comparison
print(f"\n{'='*70}")
print("FINAL COMPARISON")
print(f"{'='*70}\n")

print(f"{'Checkpoint':<25} {'Relevant':<15} {'Rate':<10}")
print(f"{'-'*50}")
for name in ["Original (Cornell)", "Stage 2", "Stage 3"]:
    r = results[name]
    print(f"{name:<25} {r['relevant_count']}/{r['total']:<10} {r['relevance_rate']:.1f}%")

# Determine best
best_name = max(results.keys(), key=lambda k: results[k]["relevance_rate"])
print(f"\n🏆 BEST: {best_name} ({results[best_name]['relevance_rate']:.1f}%)")

print(f"\n✅ Results saved to: evaluation_strict_results.json")
