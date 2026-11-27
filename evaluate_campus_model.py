"""
Evaluate original Cornell checkpoint vs new campus-fine-tuned checkpoint.
"""

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
import time

# Test questions (campus-focused)
TEST_QUESTIONS = [
    "How do I register for courses?",
    "What should I do if I forget my student portal password?",
    "How can I check my course schedule?",
    "What is the add/drop period?",
    "How do I withdraw from a course?",
    "How do I declare my major?",
    "What are prerequisites?",
    "How do I access online course materials?",
    "What should I do if I'm having trouble with a course?",
    "How do I request academic accommodations?",
    "What is academic probation?",
    "How is my GPA calculated?",
    "What happens if I fail a required course?",
    "What is a transcript and how do I request one?",
    "How do I prepare for final exams?",
]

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


def load_model(checkpoint_path: str, name: str):
    """Load a checkpoint."""
    print(f"\n📂 Loading {name}: {checkpoint_path}")
    start = time.time()
    
    base_model = AutoModelForCausalLM.from_pretrained(
        "microsoft/DialoGPT-small",
        device_map="auto",
        torch_dtype=torch.float16,
        low_cpu_mem_usage=True
    )
    
    model = PeftModel.from_pretrained(base_model, checkpoint_path)
    model.eval()
    
    tokenizer = AutoTokenizer.from_pretrained(checkpoint_path)
    tokenizer.pad_token = tokenizer.eos_token
    
    print(f"✅ Loaded in {time.time() - start:.2f}s")
    return model, tokenizer


def generate_response(model, tokenizer, question: str, device: str) -> dict:
    """Generate and evaluate response."""
    input_text = question + tokenizer.eos_token
    inputs = tokenizer.encode(input_text, return_tensors="pt")
    attention_mask = torch.ones_like(inputs)
    
    inputs = inputs.to(device)
    attention_mask = attention_mask.to(device)
    
    start_time = time.time()
    
    with torch.no_grad():
        outputs = model.generate(
            inputs,
            attention_mask=attention_mask,
            **GENERATION_CONFIG
        )
    
    generation_time = time.time() - start_time
    
    full_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
    answer = full_text[len(question):].strip()
    
    # Quality checks
    is_empty = len(answer) == 0
    word_count = len(answer.split())
    is_too_short = word_count < 3
    is_repetitive = check_repetition(answer)
    is_relevant = check_campus_relevance(answer, question)
    
    return {
        "answer": answer,
        "word_count": word_count,
        "generation_time": round(generation_time, 3),
        "is_empty": is_empty,
        "is_too_short": is_too_short,
        "is_repetitive": is_repetitive,
        "is_relevant": is_relevant,
    }


def check_repetition(text: str) -> bool:
    """Check for obvious repetition."""
    if not text:
        return False
    words = text.lower().split()
    if len(words) < 4:
        return False
    
    # Consecutive repeated words
    for i in range(len(words) - 1):
        if words[i] == words[i + 1]:
            return True
    
    # Repeated phrases
    for i in range(len(words) - 5):
        phrase = " ".join(words[i:i+3])
        rest = " ".join(words[i+3:])
        if phrase in rest:
            return True
    
    return False


def check_campus_relevance(answer: str, question: str) -> bool:
    """Check if answer is campus/academic-relevant (not movie dialogue)."""
    answer_lower = answer.lower()
    
    # Positive indicators (campus terms)
    campus_terms = [
        "course", "student", "register", "academic", "campus", "schedule",
        "portal", "advisor", "semester", "transcript", "gpa", "credit",
        "major", "degree", "enroll", "university", "college", "exam",
        "prerequisite", "accommodation", "probation", "withdrawal"
    ]
    
    # Negative indicators (movie dialogue style)
    movie_terms = [
        "guy", "girl", "dude", "yeah", "gonna", "wanna", "gotta",
        "love", "hate", "kill", "die", "dead", "movie", "scene"
    ]
    
    has_campus_terms = any(term in answer_lower for term in campus_terms)
    has_movie_terms = any(term in answer_lower for term in movie_terms)
    
    # Heuristic: relevant if campus terms present and no movie terms
    # OR if answer length is reasonable and no obvious movie dialogue
    if has_campus_terms and not has_movie_terms:
        return True
    if has_movie_terms:
        return False
    
    # For neutral cases, check if it's at least trying to answer
    # (not random movie-style commentary)
    is_question_style = "?" in answer
    is_conversational = any(word in answer_lower for word in ["you", "your", "i", "we"])
    
    return is_conversational and not is_question_style


def evaluate_checkpoint(checkpoint_path: str, name: str):
    """Evaluate a checkpoint on all questions."""
    print(f"\n{'='*70}")
    print(f"EVALUATING: {name}")
    print(f"{'='*70}")
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model, tokenizer = load_model(checkpoint_path, name)
    
    results = []
    
    print(f"\n🧪 Testing {len(TEST_QUESTIONS)} questions...")
    for i, question in enumerate(TEST_QUESTIONS, 1):
        print(f"\n[{i}/{len(TEST_QUESTIONS)}] Q: {question}")
        
        result = generate_response(model, tokenizer, question, device)
        result["question"] = question
        results.append(result)
        
        print(f"    A: {result['answer'][:100]}{'...' if len(result['answer']) > 100 else ''}")
        print(f"    Words: {result['word_count']}, Time: {result['generation_time']}s", end="")
        
        flags = []
        if result['is_empty']:
            flags.append("EMPTY")
        if result['is_too_short']:
            flags.append("SHORT")
        if result['is_repetitive']:
            flags.append("REPETITIVE")
        if not result['is_relevant']:
            flags.append("NOT RELEVANT")
        
        if flags:
            print(f", Issues: {', '.join(flags)}")
        elif result['is_relevant']:
            print(f", ✅ RELEVANT")
        else:
            print()
    
    # Summary
    total = len(results)
    empty = sum(1 for r in results if r['is_empty'])
    too_short = sum(1 for r in results if r['is_too_short'])
    repetitive = sum(1 for r in results if r['is_repetitive'])
    relevant = sum(1 for r in results if r['is_relevant'])
    avg_words = sum(r['word_count'] for r in results) / total
    
    summary = {
        "checkpoint": name,
        "total_questions": total,
        "empty_responses": empty,
        "too_short_responses": too_short,
        "repetitive_responses": repetitive,
        "relevant_responses": relevant,
        "avg_word_count": round(avg_words, 1),
        "relevance_rate": round(relevant / total * 100, 1),
        "quality_score": round((total - empty - too_short - repetitive) / total * 100, 1)
    }
    
    print(f"\n{'='*70}")
    print(f"SUMMARY: {name}")
    print(f"{'='*70}")
    print(f"Empty: {empty}/{total}")
    print(f"Too short: {too_short}/{total}")
    print(f"Repetitive: {repetitive}/{total}")
    print(f"Relevant: {relevant}/{total} ({summary['relevance_rate']}%)")
    print(f"Avg words: {avg_words:.1f}")
    print(f"Quality score: {summary['quality_score']}%")
    
    return {"summary": summary, "results": results}


def main():
    print("="*70)
    print("CHECKPOINT EVALUATION - CAMPUS FAQ FOCUS")
    print("="*70)
    
    original_checkpoint = "models/cornell_lora_v3/best_checkpoint"
    campus_checkpoint = "models/campus_lora_stage2/best_checkpoint"
    
    # Evaluate original
    original_results = evaluate_checkpoint(original_checkpoint, "ORIGINAL (Cornell)")
    
    # Evaluate campus
    campus_results = evaluate_checkpoint(campus_checkpoint, "CAMPUS (Stage 2)")
    
    # Comparison
    print(f"\n{'='*70}")
    print("COMPARISON")
    print(f"{'='*70}")
    
    orig = original_results['summary']
    camp = campus_results['summary']
    
    print(f"\nMetric                    Original    Campus      Change")
    print(f"{'-'*70}")
    print(f"Empty responses:          {orig['empty_responses']:2d}/{orig['total_questions']:2d}       "
          f"{camp['empty_responses']:2d}/{camp['total_questions']:2d}       "
          f"{camp['empty_responses'] - orig['empty_responses']:+d}")
    print(f"Too short:                {orig['too_short_responses']:2d}/{orig['total_questions']:2d}       "
          f"{camp['too_short_responses']:2d}/{camp['total_questions']:2d}       "
          f"{camp['too_short_responses'] - orig['too_short_responses']:+d}")
    print(f"Repetitive:               {orig['repetitive_responses']:2d}/{orig['total_questions']:2d}       "
          f"{camp['repetitive_responses']:2d}/{camp['total_questions']:2d}       "
          f"{camp['repetitive_responses'] - orig['repetitive_responses']:+d}")
    print(f"Relevant responses:       {orig['relevant_responses']:2d}/{orig['total_questions']:2d}       "
          f"{camp['relevant_responses']:2d}/{camp['total_questions']:2d}       "
          f"{camp['relevant_responses'] - orig['relevant_responses']:+d}")
    print(f"Relevance rate:           {orig['relevance_rate']:5.1f}%      "
          f"{camp['relevance_rate']:5.1f}%      "
          f"{camp['relevance_rate'] - orig['relevance_rate']:+.1f}%")
    print(f"Quality score:            {orig['quality_score']:5.1f}%      "
          f"{camp['quality_score']:5.1f}%      "
          f"{camp['quality_score'] - orig['quality_score']:+.1f}%")
    
    # Determine winner
    if camp['relevance_rate'] > orig['relevance_rate'] and camp['quality_score'] >= orig['quality_score']:
        print(f"\n🏆 WINNER: CAMPUS checkpoint")
        print(f"   Relevance improved: {orig['relevance_rate']:.1f}% → {camp['relevance_rate']:.1f}%")
        recommendation = "campus"
    elif orig['relevance_rate'] > camp['relevance_rate']:
        print(f"\n🏆 WINNER: ORIGINAL checkpoint (better relevance)")
        recommendation = "original"
    else:
        print(f"\n⚖️  NO CLEAR WINNER - evaluate manually")
        recommendation = "manual_review"
    
    print(f"\n📌 RECOMMENDATION: Use {recommendation.upper()} checkpoint")


if __name__ == "__main__":
    main()
