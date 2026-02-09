from flask import Flask, jsonify, request
import json
import os

app = Flask(__name__)

VALUES_DIR = "/data/values"

@app.route("/<app_name>", methods=["GET"])
def get_values(app_name):
    path = os.path.join(VALUES_DIR, f"{app_name}.value.json")

    if not os.path.exists(path):
        return jsonify({"error": "values not found"}), 404

    with open(path) as f:
        return jsonify(json.load(f))


@app.route("/<app_name>", methods=["POST"])
def update_values(app_name):
    path = os.path.join(VALUES_DIR, f"{app_name}.value.json")

    if not os.path.exists(path):
        return jsonify({"error": "values not found"}), 404

    new_values = request.json

    with open(path, "w") as f:
        json.dump(new_values, f, indent=2)

    return jsonify({
        "status": "updated",
        "app": app_name,
        "values": new_values
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002)
