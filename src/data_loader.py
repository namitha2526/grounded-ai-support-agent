"""
Data loader module for memory-efficient chunked CSV loading.
"""
import pandas as pd

def stream_csv_chunks(csv_path, chunk_size=200_000, usecols=None):
    """
    Generator yielding pandas DataFrames in chunks from a CSV file.
    
    Args:
        csv_path (str): Path to CSV file.
        chunk_size (int): Number of rows per chunk.
        usecols (list, optional): Columns to load.
        
    Yields:
        pd.DataFrame: Chunk of records.
    """
    for chunk in pd.read_csv(csv_path, chunksize=chunk_size, usecols=usecols, low_memory=False):
        yield chunk

def load_full_dataset(csv_path, usecols=None):
    """
    Loads entire CSV dataset into memory.
    
    Args:
        csv_path (str): Path to CSV file.
        usecols (list, optional): List of columns to load.
        
    Returns:
        pd.DataFrame: Complete dataframe.
    """
    return pd.read_csv(csv_path, usecols=usecols, low_memory=False)
