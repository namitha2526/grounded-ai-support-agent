"""
Unit tests for conversation reconstruction and resolution taxonomy.
"""
import pandas as pd
from src.conversations import (
    parse_response_ids, infer_and_validate_role,
    categorize_resolution, build_conversation_trees
)
from src.config import (
    RESOLUTION_RESOLVED, RESOLUTION_LIKELY_RESOLVED,
    RESOLUTION_UNRESOLVED, RESOLUTION_UNKNOWN
)

def test_parse_response_ids():
    assert parse_response_ids("2, 3") == ["2", "3"]
    assert parse_response_ids("105") == ["105"]
    assert parse_response_ids(None) == []
    assert parse_response_ids("") == []

def test_infer_and_validate_role():
    assert infer_and_validate_role(True, "115712") == "customer"
    assert infer_and_validate_role(False, "sprintcare") == "brand"
    assert infer_and_validate_role(True, "AmazonHelp", known_brands={"AmazonHelp"}) == "brand"

def test_categorize_resolution():
    # Customer thanking brand
    turns_resolved = [
        {"role": "customer", "text": "My phone is broken"},
        {"role": "brand", "text": "Try restarting"},
        {"role": "customer", "text": "Thanks that worked!"}
    ]
    assert categorize_resolution(turns_resolved) == RESOLUTION_RESOLVED
    
    # DM redirect
    turns_dm = [
        {"role": "customer", "text": "Help with bill"},
        {"role": "brand", "text": "Please send us a DM with your account number."}
    ]
    assert categorize_resolution(turns_dm) == RESOLUTION_UNKNOWN

    # Unresolved customer grievance
    turns_unresolved = [
        {"role": "brand", "text": "Did you try updating?"},
        {"role": "customer", "text": "Yes and it still does not work, this is terrible!"}
    ]
    assert categorize_resolution(turns_unresolved) == RESOLUTION_UNRESOLVED

def test_build_conversation_trees():
    df = pd.DataFrame([
        {
            "tweet_id": 1,
            "author_id": "sprintcare",
            "inbound": False,
            "created_at": "Tue Oct 31 22:10:47 +0000 2017",
            "text": "I can help",
            "response_tweet_id": "2",
            "in_response_to_tweet_id": 3
        },
        {
            "tweet_id": 2,
            "author_id": "115712",
            "inbound": True,
            "created_at": "Tue Oct 31 22:11:45 +0000 2017",
            "text": "how do you propose we do that",
            "response_tweet_id": None,
            "in_response_to_tweet_id": 1
        },
        {
            "tweet_id": 3,
            "author_id": "115712",
            "inbound": True,
            "created_at": "Tue Oct 31 22:08:27 +0000 2017",
            "text": "I have sent several private messages",
            "response_tweet_id": "1",
            "in_response_to_tweet_id": None
        }
    ])
    
    convs, anomalies = build_conversation_trees(df)
    assert len(convs) == 1
    root_conv = convs["3"]
    assert root_conv["turn_count"] == 3
    assert root_conv["brand"] == "sprintcare"
