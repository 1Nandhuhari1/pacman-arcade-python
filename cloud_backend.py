import os
# pyrefly: ignore [missing-import]
from google.cloud import firestore
# pyrefly: ignore [missing-import]
from google.cloud import storage

PROJECT_ID = "pacman-backend-d0bwn2"
BUCKET_NAME = f"{PROJECT_ID}-saves"

try:
    db = firestore.Client(project=PROJECT_ID)
except Exception as e:
    print(f"Warning: Failed to initialize Firestore client: {e}")
    db = None

try:
    storage_client = storage.Client(project=PROJECT_ID)
except Exception as e:
    print(f"Warning: Failed to initialize Storage client: {e}")
    storage_client = None

def get_high_score():
    if not db:
        return 0
    try:
        doc_ref = db.collection("scores").document("global")
        doc = doc_ref.get()
        if doc.exists:
            return doc.to_dict().get("high_score", 0)
        return 0
    except Exception as e:
        print(f"Failed to get high score from Firestore: {e}")
        return 0

def save_high_score(score):
    if not db:
        return
    try:
        doc_ref = db.collection("scores").document("global")
        current_score = get_high_score()
        if score > current_score:
            doc_ref.set({"high_score": score}, merge=True)
            print(f"Global High Score updated in Firestore: {score}")
    except Exception as e:
        print(f"Failed to save high score to Firestore: {e}")

def save_game_log_to_storage(score, level, reason):
    if not storage_client:
        return
    try:
        bucket = storage_client.bucket(BUCKET_NAME)
        if not bucket.exists():
            print(f"Creating bucket {BUCKET_NAME}...")
            bucket = storage_client.create_bucket(BUCKET_NAME)
        
        # Save a text log of the game
        import time
        timestamp = int(time.time())
        blob = bucket.blob(f"game_over_{timestamp}.txt")
        log_content = f"Game Over ({reason})!\nScore: {score}\nLevel: {level}\nTime: {timestamp}"
        blob.upload_from_string(log_content)
        print(f"Game log saved to Cloud Storage: {blob.name}")
    except Exception as e:
        print(f"Failed to save game log to Storage: {e}")

def save_score_to_leaderboard(name, score):
    if not db:
        print(f"Offline Mode: Score for {name} ({score}) not saved to cloud.")
        return
    try:
        import time
        doc_data = {
            "name": name,
            "score": score,
            "timestamp": int(time.time())
        }
        db.collection("leaderboard").add(doc_data)
        print(f"Score for {name} ({score}) saved to Firestore leaderboard.")
    except Exception as e:
        print(f"Failed to save score to leaderboard: {e}")

def get_top_scores(limit=5):
    fallback_scores = [
        {"name": "ALPHA", "score": 1200},
        {"name": "BRAVO", "score": 850},
        {"name": "CHARL", "score": 500},
        {"name": "DELTA", "score": 300},
        {"name": "ECHO", "score": 100}
    ]
    if not db:
        return fallback_scores
    try:
        docs = db.collection("leaderboard").order_by("score", direction=firestore.Query.DESCENDING).limit(limit).stream()
        scores = []
        for d in docs:
            scores.append(d.to_dict())
        return scores if scores else fallback_scores
    except Exception as e:
        print(f"Failed to fetch top scores from Firestore: {e}")
        return fallback_scores
