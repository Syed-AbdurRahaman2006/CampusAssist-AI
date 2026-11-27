"""
Quick test of the campus-improved generative model.
"""

import sys
sys.path.insert(0, ".")

from chatbot_pipelines import generative_pipeline, retrieval_pipeline

TEST_QUESTIONS = [
    "How do I register for courses?",
    "What should I do if I forget my password?",
    "How do I withdraw from a course?",
    "What are prerequisites?",
    "How is my GPA calculated?",
]

print("="*70)
print("TESTING CAMPUS-IMPROVED GENERATIVE MODEL")
print("="*70)
print(f"Checkpoint: models/campus_lora_stage2/best_checkpoint\n")

for i, question in enumerate(TEST_QUESTIONS, 1):
    print(f"\n[{i}/{len(TEST_QUESTIONS)}] {question}")
    print("-"*70)
    
    # Retrieval
    ret_result = retrieval_pipeline(question)
    print(f"📚 RETRIEVAL: {ret_result['answer'][:100]}...")
    
    # Generative
    gen_result = generative_pipeline(question)
    if gen_result['error']:
        print(f"❌ GENERATIVE ERROR: {gen_result['error']}")
    else:
        print(f"🤖 GENERATIVE: {gen_result['answer']}")

print(f"\n{'='*70}")
print("TEST COMPLETE")
print(f"{'='*70}")
