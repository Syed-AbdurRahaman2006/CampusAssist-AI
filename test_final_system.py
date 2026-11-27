"""
Final System Test - Both Retrieval and Generative Models
"""

import sys
sys.path.insert(0, '.')

from chatbot_pipelines import retrieval_pipeline, generative_pipeline, comparison_pipeline, load_generative_model

TEST_QUESTIONS = [
    "Hello, how are you?",
    "What are the library timings?",
    "What are college timings?",
    "What is RAG?",
    "What is fine-tuning?",
    "What is the hostel application process?",
    "How do I prepare for examinations?",
    "How can I apply for internships?",
    "What is machine learning?",
    "What is the weather on Mars?",
]

print("="*70)
print("FINAL SYSTEM TEST")
print("="*70)

# Load generative model
print("\n📦 Loading generative model...")
success, error = load_generative_model()
if success:
    print("✓ Generative model loaded")
else:
    print(f"✗ Generative model failed: {error}")

print("\n" + "="*70)
print("TESTING QUESTIONS")
print("="*70)

for i, question in enumerate(TEST_QUESTIONS, 1):
    print(f"\n{'='*70}")
    print(f"Q{i}: {question}")
    print(f"{'='*70}")
    
    # Test retrieval
    print("\n📚 RETRIEVAL:")
    try:
        retrieval_result = retrieval_pipeline(question)
        print(f"Answer: {retrieval_result['answer']}")
        print(f"Confidence: {retrieval_result['confidence']:.2f}")
        print(f"Source: {retrieval_result['source']}")
        if retrieval_result.get('matched_faq'):
            print(f"Matched: {retrieval_result['matched_faq']}")
    except Exception as e:
        print(f"ERROR: {e}")
    
    # Test generative
    print("\n🤖 GENERATIVE:")
    try:
        generative_result = generative_pipeline(question)
        if generative_result.get('error'):
            print(f"ERROR: {generative_result['error']}")
        else:
            answer = generative_result.get('answer', '')
            if answer:
                print(f"Answer: {answer}")
            else:
                print("Answer: [empty response]")
    except Exception as e:
        print(f"ERROR: {e}")

print("\n" + "="*70)
print("TEST COMPLETE")
print("="*70)
