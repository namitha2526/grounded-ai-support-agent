"""
Conversation reconstruction and analysis module.
Handles tree/chain reconstruction, parent pointers, role validation, anomaly tracking,
and conservative 4-tier resolution categorization.
"""
import pandas as pd
import re
from src.config import (
    COL_TWEET_ID, COL_AUTHOR_ID, COL_INBOUND, COL_CREATED_AT,
    COL_TEXT, COL_RESPONSE_TWEET_ID, COL_IN_RESPONSE_TO_TWEET_ID,
    RESOLUTION_RESOLVED, RESOLUTION_LIKELY_RESOLVED,
    RESOLUTION_UNRESOLVED, RESOLUTION_UNKNOWN
)
from src.preprocessing import clean_text

def normalize_id(val):
    """
    Normalizes tweet_id / author_id / parent_id strings:
    - Handles float values from pandas (e.g. 3.0 -> "3")
    - Strips whitespace and handles NaNs.
    """
    if pd.isna(val) or val is None:
        return None
    s = str(val).strip()
    if not s or s.lower() == 'nan' or s.lower() == 'null':
        return None
    if s.endswith('.0'):
        s = s[:-2]
    return s

def parse_response_ids(val):
    """
    Parses response_tweet_id field, which can contain a single ID,
    a comma-separated list of IDs (e.g. '2, 3'), or empty NaN.
    """
    if pd.isna(val) or val is None:
        return []
    s = str(val).strip()
    if not s or s.lower() == 'nan':
        return []
    parts = []
    for p in s.split(','):
        norm = normalize_id(p)
        if norm:
            parts.append(norm)
    return parts

def infer_and_validate_role(inbound_val, author_id, known_brands=None):
    """
    Infers role from `inbound` boolean and validates against known brand handles.
    
    Args:
        inbound_val (bool): True if customer->brand, False if brand->customer.
        author_id (str): Author ID string.
        known_brands (set): Set of known brand author IDs.
        
    Returns:
        str: 'customer' or 'brand'.
    """
    is_inbound = bool(inbound_val)
    if known_brands and author_id in known_brands:
        return "brand"
    # Usually brand author_ids are non-numeric strings (e.g. 'sprintcare', 'AmazonHelp')
    if isinstance(author_id, str) and not author_id.isdigit():
        return "brand"
    
    return "customer" if is_inbound else "brand"

def categorize_resolution(turns):
    """
    Categorizes conversation resolution into a conservative 4-tier taxonomy:
    - 'resolved': Customer explicitly confirms issue is fixed / thanks the brand.
    - 'likely_resolved': Brand provided assistance/answer and conversation ended naturally without customer grievance.
    - 'unresolved': Ends on a customer message expressing unresolved grievance or unanswered question.
    - 'unknown': Single turn, DM redirection ('DM us'), generic sign-off ('we will look into it'), or ambiguous.
    """
    if not turns:
        return RESOLUTION_UNKNOWN
    
    last_turn = turns[-1]
    last_role = last_turn.get("role")
    last_text = last_turn.get("text", "").lower()
    
    # Check for DM redirection in brand messages
    dm_phrases = ["dm us", "send us a dm", "private message", "direct message", "send a message"]
    contains_dm_redirect = any(
        any(phrase in turn.get("text", "").lower() for phrase in dm_phrases)
        for turn in turns if turn.get("role") == "brand"
    )
    
    # Check for explicit customer thank-you / confirmation
    thank_words = ["thank", "thanks", "thx", "appreciate", "worked", "fixed", "resolved", "got it", "awesome", "perfect"]
    customer_thanks = any(
        any(w in turn.get("text", "").lower() for w in thank_words)
        for turn in turns if turn.get("role") == "customer"
    )
    
    if customer_thanks:
        return RESOLUTION_RESOLVED
    
    if contains_dm_redirect:
        return RESOLUTION_UNKNOWN
    
    if last_role == "customer":
        return RESOLUTION_UNRESOLVED
    
    if last_role == "brand":
        placeholder_phrases = ["look into this", "looking into this", "working on it", "bear with us", "stay tuned"]
        is_placeholder = any(p in last_text for p in placeholder_phrases)
        if is_placeholder:
            return RESOLUTION_UNKNOWN
        return RESOLUTION_LIKELY_RESOLVED
    
    return RESOLUTION_UNKNOWN

def build_conversation_trees(df):
    """
    Reconstructs multi-turn conversation trees from dataframe.
    
    Returns:
        dict: Mapping of root_tweet_id -> conversation_dict
        dict: Anomaly metrics summary
    """
    lookup = {}
    for row in df.itertuples(index=False):
        tid = normalize_id(getattr(row, COL_TWEET_ID))
        if not tid:
            continue
        parent_id = normalize_id(getattr(row, COL_IN_RESPONSE_TO_TWEET_ID))
        
        lookup[tid] = {
            "tweet_id": tid,
            "author_id": str(getattr(row, COL_AUTHOR_ID)).strip(),
            "inbound": bool(getattr(row, COL_INBOUND)),
            "created_at": str(getattr(row, COL_CREATED_AT)),
            "text": clean_text(getattr(row, COL_TEXT)),
            "response_tweet_id": parse_response_ids(getattr(row, COL_RESPONSE_TWEET_ID)),
            "in_response_to_tweet_id": parent_id
        }
    
    root_map = {}
    missing_parents = 0
    cycles_detected = 0
    
    for tid, node in lookup.items():
        curr = tid
        visited = set()
        while True:
            visited.add(curr)
            parent = lookup[curr]["in_response_to_tweet_id"] if curr in lookup else None
            
            if parent is None:
                root_map[tid] = curr
                break
            if parent not in lookup:
                missing_parents += 1
                root_map[tid] = curr
                break
            if parent in visited:
                cycles_detected += 1
                root_map[tid] = curr
                break
            curr = parent
            
    groups = {}
    for tid, root_id in root_map.items():
        groups.setdefault(root_id, []).append(lookup[tid])
        
    conversations = {}
    for root_id, nodes in groups.items():
        sorted_nodes = sorted(nodes, key=lambda x: int(x["tweet_id"]) if x["tweet_id"].isdigit() else x["tweet_id"])
        
        brand_name = None
        for n in sorted_nodes:
            if not n["author_id"].isdigit():
                brand_name = n["author_id"]
                break
        
        turns = []
        for n in sorted_nodes:
            role = infer_and_validate_role(n["inbound"], n["author_id"])
            turns.append({
                "tweet_id": n["tweet_id"],
                "author": n["author_id"],
                "role": role,
                "created_at": n["created_at"],
                "text": n["text"]
            })
            
        res_cat = categorize_resolution(turns)
        
        conversations[root_id] = {
            "conversation_id": root_id,
            "brand": brand_name or "unknown",
            "turn_count": len(turns),
            "resolution_status": res_cat,
            "turns": turns
        }
        
    anomalies = {
        "missing_parents_count": missing_parents,
        "cycles_count": cycles_detected,
        "total_roots": len(conversations)
    }
    
    return conversations, anomalies
