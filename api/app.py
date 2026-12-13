import os
import socket

from flask import Flask, jsonify
from redis import Redis
from redis.exceptions import RedisError

app = Flask(__name__)
db = Redis(
    host=os.environ.get("REDIS_HOST", "redis"),
    port=6379,
    password=os.environ["REDIS_PASSWORD"],
    socket_connect_timeout=1,
    socket_timeout=1,
    decode_responses=True,
)


@app.get("/")
def index():
    try:
        visits = db.incr("visitas")
        return jsonify(hostname=socket.gethostname(), visitas=visits)
    except RedisError:
        return jsonify(error="Redis no disponible"), 503


@app.get("/health")
def health():
    try:
        db.ping()
        return jsonify(status="ok"), 200
    except RedisError:
        return jsonify(status="unhealthy"), 503
