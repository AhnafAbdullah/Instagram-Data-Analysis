import json
import os
from typing import Set, List, Dict, Any

# Constants for file paths
FOLLOWING_FILE = r"insta_data/connections/followers_and_following/following.json"
FOLLOWERS_FILE = r"insta_data/connections/followers_and_following/followers_1.json"
OUTPUT_UNREQUITED = "unrequited_follows.txt"
OUTPUT_FANS = "fans.txt"

def load_json_data(filepath: str) -> Any:
    """Loads JSON data from a file with error handling."""
    if not os.path.exists(filepath):
        print(f"Error: File not found at {filepath}")
        return {}
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError:
        print(f"Error: Failed to decode JSON from {filepath}")
        return {}
    except Exception as e:
        print(f"An unexpected error occurred reading {filepath}: {e}")
        return {}

def extract_following_set(data: Any) -> Set[str]:
    """
    Extracts titles from following.json.
    Structure: relationships_following -> list of items -> item['title']
    """
    usernames = set()
    items = []
    
    # Locate data list
    if isinstance(data, dict):
        if "relationships_following" in data:
            items = data["relationships_following"]
        else:
            # Fallback
            for k, v in data.items():
                if isinstance(v, list):
                    items = v
                    break
    elif isinstance(data, list):
        items = data
        
    for item in items:
        if isinstance(item, dict):
            if 'title' in item:
                usernames.add(item['title'].lower())
            elif 'string_list_data' in item:
                 try:
                     usernames.add(item['string_list_data'][0]['value'].lower())
                 except:
                     pass
    return usernames

def extract_followers_set(data: Any) -> Set[str]:
    """
    Extracts values from followers_1.json.
    Structure: list of items -> item['string_list_data'][0]['value']
    """
    usernames = set()
    items = []
    
    # Locate data list
    if isinstance(data, list):
        items = data
    elif isinstance(data, dict):
        if "relationships_followers" in data:
            items = data["relationships_followers"]
        else:
            # Fallback
            for k, v in data.items():
                if isinstance(v, list):
                    items = v
                    break
                    
    for item in items:
        try:
            if 'string_list_data' in item:
                val = item['string_list_data'][0]['value']
                usernames.add(val.lower())
            elif 'title' in item:
                usernames.add(item['title'].lower())
        except (IndexError, KeyError, TypeError):
            continue
            
    return usernames

def write_list_to_file(user_set: Set[str], filename: str):
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            for user in sorted(user_set):
                f.write(f"{user}\n")
        print(f"Successfully wrote {len(user_set)} users to {filename}")
    except IOError as e:
        print(f"Error writing to {filename}: {e}")

def main():
    print("Starting Instagram Follower Analysis...")
    print("-" * 30)
    
    # 1. Load Data
    following_data = load_json_data(FOLLOWING_FILE)
    followers_data = load_json_data(FOLLOWERS_FILE)
    
    if not following_data or not followers_data:
        print("Failed to load data.")
        return

    # 2. Extract sets
    print("Extracting datasets...")
    following_set = extract_following_set(following_data)
    followers_set = extract_followers_set(followers_data)
    
    print(f"Total Following: {len(following_set)}")
    print(f"Total Followers: {len(followers_set)}")
    print("-" * 30)

    # 3. Calculate Differences
    # Unrequited: I follow them, they don't follow me
    unrequited_set = following_set - followers_set
    
    # Fans: They follow me, I don't follow them
    fans_set = followers_set - following_set
    
    # 4. output 
    print(f"Unrequited Follows (You follow, they don't): {len(unrequited_set)}")
    write_list_to_file(unrequited_set, OUTPUT_UNREQUITED)
    
    print("-" * 30)
    
    print(f"Fans (They follow, you don't): {len(fans_set)}")
    write_list_to_file(fans_set, OUTPUT_FANS)
    
    print("-" * 30)
    print("Analysis Complete.")

if __name__ == "__main__":
    main()
