import os
from pathlib import Path
from flask import Flask, render_template, jsonify, request
from utils.outbound_logger import logger, LOG_FILE, ROOT_DIR, visit_outbound_page
from dotenv import load_dotenv

load_dotenv()


PORT = int(os.getenv("PORT", 3666))
DEFAULT_TARGET = os.getenv("DEFAULT_TARGET_URL", "https://httpbin.org/delay/1")
TIMEOUT = int(os.getenv("REQUEST_TIMEOUT_SECONDS", 10))


app = Flask(__name__, template_folder="templates", static_folder="static")

@app.route("/")
def dashboard():
    return render_template("index.html", default_url=DEFAULT_TARGET)



@app.route("/api/visit", methods=["POST"])
def trigger_outbound_visit():
    """
    API endpoint: accepts a target URL (or uses default), visits it,
    logs the duration to file, and returns the metrics.
    """
    data = request.get_json(silent=True) or {}
    target_url = data.get("target_url") or DEFAULT_TARGET

    result = visit_outbound_page(target_url, timeout=TIMEOUT)
    return jsonify(result)


@app.route("/api/logs", methods=['GET'])
def get_recent_logs():
    """get the last 15 entries from logs/outbound_visits.log"""
    if not LOG_FILE.exists():
        return jsonify({"logs": []})
    
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    # Get last 15 entries
    recent_logs = [line.strip() for line in lines[-15:]]
    return jsonify({"logs": recent_logs})


if __name__ == "__main__":
    cert_path = ROOT_DIR.joinpath("certificates", "localhost.pem")
    key_path = ROOT_DIR.joinpath("certificates", "localhost-key.pem")
    print(f"Monitoring server running on http://localhost:{PORT}")
    app.run(host="0.0.0.0", port=PORT, debug=True, ssl_context=(cert_path, key_path))


