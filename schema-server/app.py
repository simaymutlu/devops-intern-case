from flask import Flask, jsonify
import json
import os

app = Flask(__name__)

SCHEMA_DIR = "/data/schemas"

@app.route("/<app_name>")
def get_schema(app_name):
    path = os.path.join(SCHEMA_DIR, f"{app_name}.schema.json")

    if not os.path.exists(path):
        return jsonify({"error": "schema not found"}), 404

    with open(path) as f:
        schema = json.load(f)

    return jsonify(schema)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
