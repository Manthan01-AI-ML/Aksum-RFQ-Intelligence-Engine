# utils.py
# helper functions used across the project

import os
import json
from datetime import datetime


def load_json(filepath):
    """load json file and return data"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"file not found: {filepath}")
        return None
    except json.JSONDecodeError as e:
        print(f"json error in {filepath}: {e}")
        return None


def save_json(data, filepath):
    """save data to json file"""
    # create directory if needed
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, default=str)


def get_timestamp():
    """get current timestamp string"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def truncate_text(text, max_length=100):
    """truncate text with ellipsis"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def normalize_text(text):
    """basic text normalization"""
    if not text:
        return ""
    
    # lowercase and strip
    text = text.lower().strip()
    
    # remove extra whitespace
    text = ' '.join(text.split())
    
    return text