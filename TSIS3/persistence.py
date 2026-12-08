import json
import os

BASE_DIR = os.path.dirname(__file__)
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")
LEADERBOARD_FILE = os.path.join(BASE_DIR, "leaderboard.json")


def load_settings():
    default = {"sound": True, "car_color": "blue", "difficulty": "Normal"}
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            default.update(json.load(file))
    except:
        save_settings(default)
    return default


def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)


def load_scores():
    try:
        with open(LEADERBOARD_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except:
        return []


def save_score(username, score, distance):
    scores = load_scores()
    scores.append({"name": username, "score": int(score), "distance": int(distance)})
    scores.sort(key=lambda item: item["score"], reverse=True)
    with open(LEADERBOARD_FILE, "w", encoding="utf-8") as file:
        json.dump(scores[:10], file, indent=4)
