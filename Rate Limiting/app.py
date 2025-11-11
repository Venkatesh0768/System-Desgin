from fastapi import FastAPI, Request, HTTPException
import time
import threading

app = FastAPI()

# -------------------- Token Bucket Limiter --------------------
class TokenBucket:
    def __init__(self, capacity: float, refill_rate: float):
        self.capacity = float(capacity)
        self.refill_rate = float(refill_rate)  # tokens added per second
        self.tokens = float(capacity)
        self.last_refill = time.time()
        self.lock = threading.Lock()

    def consume(self, tokens: float = 1.0) -> bool:
        with self.lock:
            now = time.time()
            elapsed = now - self.last_refill
            self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
            self.last_refill = now

            if self.tokens >= tokens:
                self.tokens -= tokens
                return True
            return False

# Manage buckets per user/IP
buckets = {}
lock = threading.Lock()

def get_bucket(key: str):
    with lock:
        if key not in buckets:
            # 5 requests max, refilling 1 token per second
            buckets[key] = TokenBucket(capacity=5, refill_rate=1)
        return buckets[key]

# -------------------- API Route --------------------
@app.get("/test")
async def test_rate_limit(request: Request):
    client_ip = request.client.host
    bucket = get_bucket(client_ip)
    if not bucket.consume():
        raise HTTPException(status_code=429, detail="Rate limit exceeded. Try again later.")
    return {"message": "Request successful", "client": client_ip}

# -------------------- Root Route --------------------
@app.get("/")
def root():
    return {"message": "Rate limiter API is running!"}
