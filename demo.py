import json
from src.agent import AmazonSupportAgent

def main():
    print("==================================================")
    print("AMAZON HELP SUPPORT AGENT - 10 BENCHMARK QUERIES TEST")
    print("==================================================")
    agent = AmazonSupportAgent()

    test_queries = [
        "Where is my package? The tracking hasn't updated in three days.",
        "How do I return something I bought from Amazon?",
        "My credit card was charged twice for the same order.",
        "I can't log into my Amazon account.",
        "Can I change the delivery address before my order ships?",
        "My package says delivered but I never received it"
    ]

    for idx, q in enumerate(test_queries, 1):
        print(f"\n==================================================")
        print(f"QUERY #{idx}: '{q}'")
        print(f"==================================================")
        
        # Step-by-step trace
        clf_res = agent.classifier.classify(q)
        candidates = agent.retriever.retrieve(q, top_k=20)
        reranked = agent.reranker.rerank(q, candidates, top_n=3)
        res = agent.handle(q)

        print(f"Input: {q}")
        print(f"Intent: {res['intent']}")
        print(f"Intent Confidence: {res['intent_confidence']}")
        print(f"Alternatives: {json.dumps(res.get('alternatives', []), indent=2)}")
        print("\nTop Retrieved Evidence Items:")
        for rank, item in enumerate(reranked, 1):
            print(f"  [{rank}] Conversation ID: {item.get('conversation_id')}")
            print(f"      Customer Message: {item.get('customer_message')}")
            print(f"      Brand Response: {item.get('brand_response')}")
            print(f"      Retrieval Score: {item.get('retrieval_score')} | Reranker Score: {item.get('reranker_score')}")
        print(f"\nReranker Scores: {[item.get('reranker_score') for item in reranked]}")
        print(f"Generated Response: {res['response']}")
        print(f"Decision: {res['decision']}")
        print(f"Escalation Reason: {res['escalation_reason']}")
        print(f"Evidence IDs: {res['evidence_ids']}")

if __name__ == "__main__":
    main()
