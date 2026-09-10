"""
Configuration module for Hiver Take-Home Assignment (Phase 1).
"""
import os

# Base Directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
DATA_PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
RESULTS_DIR = os.path.join(BASE_DIR, "results")
DOCS_DIR = os.path.join(BASE_DIR, "docs")

# File Paths
RAW_CSV_PATH = os.path.join(DATA_RAW_DIR, "twcs.csv")
DATA_PROFILE_PATH = os.path.join(RESULTS_DIR, "data_profile.json")
BRAND_ANALYSIS_PATH = os.path.join(RESULTS_DIR, "brand_analysis.csv")
SAMPLE_CONVERSATIONS_PATH = os.path.join(RESULTS_DIR, "sample_conversations.json")
DATA_ANALYSIS_DOC = os.path.join(DOCS_DIR, "DATA_ANALYSIS.md")
MODEL_PLAN_DOC = os.path.join(DOCS_DIR, "MODEL_PLAN.md")

# Processing Configuration
CHUNK_SIZE = 200_000

# CSV Schema
COL_TWEET_ID = "tweet_id"
COL_AUTHOR_ID = "author_id"
COL_INBOUND = "inbound"
COL_CREATED_AT = "created_at"
COL_TEXT = "text"
COL_RESPONSE_TWEET_ID = "response_tweet_id"
COL_IN_RESPONSE_TO_TWEET_ID = "in_response_to_tweet_id"

# Resolution Taxonomy
RESOLUTION_RESOLVED = "resolved"
RESOLUTION_LIKELY_RESOLVED = "likely_resolved"
RESOLUTION_UNRESOLVED = "unresolved"
RESOLUTION_UNKNOWN = "unknown"
