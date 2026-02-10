import time
import random
import requests

BACKEND_API = "http://127.0.0.1:8000/api/log/"

EVENTS = ["RENAME", "MODIFY", "DELETE"]
FILES = ["test.txt", "notes.docx", "data.csv", "report.pdf"]
PROCESSES = ["explorer.exe", "python.exe", "unknown_process"]

def simulate_file_activity():
    data = {
        "filename": random.choice(FILES),
        "event": random.choice(EVENTS),
        "process": random.choice(PROCESSES)
    }

    try:
        response = requests.post(BACKEND_API, json=data, timeout=3)
        if response.status_code == 201:
            print("Logged:", response.json())
        else:
            print("Failed:", response.text)

    except requests.exceptions.RequestException as e:
        print("Backend not reachable:", e)


if __name__ == "__main__":
    print("Starting file activity simulation...")
    while True:
        simulate_file_activity()
        time.sleep(5)

