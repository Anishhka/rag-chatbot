import os
import sys
import json
import time
from datetime import datetime

# Add project root to path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from src.generation.chain import answer_query

QUESTIONS = [
    "What is the candidate's full name?",
    "What degree does Anishka hold?",
    "Which university did she attend for B.Tech?",
    "What is her contact phone number?",
    "List her core programming skills.",
    "What was her role at Acmegrade and what did she build there?",
    "When did her Acmegrade internship take place?",
    "What deep learning frameworks did she use?",
    "What was her role at CoolBoots Media?",
    "Does she have experience with Spring Framework and Kafka?",
    "What libraries does she know for Data Analysis?",
    "What project did she build for flight delay analysis?",
    "What is her career objective?",
    "Does she have any AWS certifications or coursework?",
    "What soft skills are listed in her resume?",
    "What did she do in her JP Morgan Chase job simulation?",
    "Is she proficient in SQL?",
    "What certifications does she hold from Coursera?",
    "What tools does she use for Quality Assurance testing?",
    "Does her resume mention any GitHub profile link?"
]

def run_stress_test():
    print(f"🚀 Starting RAG Stress Test ({len(QUESTIONS)} questions)...")
    results = []
    passed = 0
    total_latency = 0
    
    for i, q in enumerate(QUESTIONS):
        print(f"[{i+1}/{len(QUESTIONS)}] Processing: {q[:50]}...")
        start = time.time()
        try:
            response = answer_query(q, session_id="stress_test")
            latency = time.time() - start
            
            verdict = response.get("verification", {}).get("verdict", "N/A")
            reason = response.get("verification", {}).get("reason", "N/A")
            
            results.append({
                "question": q,
                "answer": response.get("answer"),
                "verdict": verdict,
                "reason": reason,
                "latency": f"{latency:.2f}s"
            })
            
            if verdict == "PASS":
                passed += 1
            total_latency += latency
            
        except Exception as e:
            print(f"❌ Error on question {i+1}: {e}")
            results.append({"question": q, "error": str(e)})

    # Summary
    print("\n" + "="*50)
    print("📊 STRESS TEST SUMMARY")
    print("="*50)
    print(f"Total Questions: {len(QUESTIONS)}")
    print(f"Faithfulness Pass Rate: {passed}/{len(QUESTIONS)} ({(passed/len(QUESTIONS))*100:.1f}%)")
    print(f"Average Latency: {total_latency/len(QUESTIONS):.2f}s")
    print("="*50)
    
    # Save to file
    report_file = f"eval/report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, "w") as f:
        json.dump(results, f, indent=4)
    print(f"✅ Full report saved to: {report_file}")

if __name__ == "__main__":
    if not os.path.exists("logs"):
        os.makedirs("logs")
    run_stress_test()
