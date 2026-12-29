import os
from pathlib import Path
from flask import Flask, render_template
from utils.outbound_logger import logger
from dotenv import load_dotenv

load_dotenv()

PORT = int(os.getenv("PORT", 3666))

app = Flask(__name__, template_folder="templates", static_folder="static")

@app.route("/")
def dashboard():
    return render_template("index.html")



if __name__ == '__main__':
    app.run(port=PORT)
    logger.info("tschümperlin")


