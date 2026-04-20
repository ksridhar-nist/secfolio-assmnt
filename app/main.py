from fastapi import FastAPI
from threading import Thread
import time

app = FastAPI()

# In-memory queue + cache
queue = []
cache = {}
rate_limit = {"count": 0, "time": time.time()}

LIMIT = 300
WINDOW = 60


def worker():
    while True:
        if queue:
            prompt = queue.pop(0)

            # rate limiting
            current_time = time.time()
            if current_time - rate_limit["time"] > WINDOW:
                rate_limit["count"] = 0
                rate_limit["time"] = current_time

            if rate_limit["count"] >= LIMIT:
                time.sleep(1)
                continue

            rate_limit["count"] += 1

            # simulate LLM
            time.sleep(1)
            response = f"Processed: {prompt}"

            cache[prompt] = response

        else:
            time.sleep(0.5)


# start worker thread
Thread(target=worker, daemon=True).start()


@app.get("/")
def home():
    return {"message": "System Running (No Redis Mode)"}


@app.post("/prompt")
def process_prompt(prompt: str):
    if prompt in cache:
        return {"status": "cached", "response": cache[prompt]}

    queue.append(prompt)
    return {"status": "queued"}