"""
Unit tests for FAISS vector search and retrieval engine.
"""
from src.retrieval import FAISSRetriever

def test_faiss_retriever_build_and_retrieve():
    records = [
        {
            "conversation_id": "101",
            "customer_issue": "Where is my package?",
            "brand_response": "Check tracking link",
            "resolution_status": "resolved"
        },
        {
            "conversation_id": "102",
            "customer_issue": "Kindle book error code 500",
            "brand_response": "Restart device",
            "resolution_status": "resolved"
        }
    ]
    
    retriever = FAISSRetriever()
    retriever.build_index(records)
    
    results = retriever.retrieve("my package tracking is missing", top_k=2)
    assert len(results) == 2
    assert results[0]["conversation_id"] == "101"
    assert "similarity_score" in results[0]
