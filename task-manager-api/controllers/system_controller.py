from flask import jsonify

from utils.datetime_utils import utc_now


def health():
    return {"status": "ok", "timestamp": str(utc_now())}


def index():
    return {"message": "Task Manager API", "version": "1.0"}
