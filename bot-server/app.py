from flask import Flask, request, jsonify
import requests
import json

app = Flask(__name__)

# Ollama (local LLM) endpoint
OLLAMA_URL = "http://host.docker.internal:11434/api/generate"
MODEL = "gemma3:4b"

# Allowed applications (single source of truth)
APP_NAMES = ["tournament", "matchmaking", "chat"]


def call_llm(prompt: str) -> str:
    """
    Sends a prompt to the local Ollama LLM and returns the raw response text.
    """
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False
    }
    response = requests.post(OLLAMA_URL, json=payload, timeout=60)
    response.raise_for_status()
    return response.json()["response"]


def clean_json(text: str) -> str:
    """
    Cleans common LLM formatting issues (markdown code blocks, extra text)
    and returns a string that should contain pure JSON.
    """
    text = text.strip()

    # Remove markdown code blocks if present
    if text.startswith("```"):
        text = text.replace("```json", "")
        text = text.replace("```", "")
        text = text.strip()

    return text


@app.route("/message", methods=["POST"])
def message():
    data = request.get_json(force=True)
    user_input = data.get("input")

    if not user_input:
        return jsonify({"error": "Missing input"}), 400

    # -------------------------------
    # 1. Ask AI to extract app name
    # -------------------------------
    app_prompt = f"""
You are extracting an application name.

Allowed application names:
{", ".join(APP_NAMES)}

Rules:
- Respond with ONLY ONE of the allowed names
- If none match, respond with "unknown"
- Do NOT explain anything

Request:
"{user_input}"
"""

    app_name_raw = call_llm(app_prompt).strip().lower()

    if app_name_raw not in APP_NAMES:
        return jsonify({
            "error": f"AI could not determine application name from: {app_name_raw}"
        }), 400

    app_name = app_name_raw

    # -------------------------------
    # 2. Fetch schema and values
    # -------------------------------
    try:
        schema_resp = requests.get(
            f"http://schema-server:5001/{app_name}",
            timeout=10
        )

        if schema_resp.status_code != 200:
            return jsonify({
                "app": app_name,
                "status": "persisted",
                "updated_values": {"error": "schema not found"}
            }), 200

        schema = schema_resp.json()

        values = requests.get(
            f"http://values-server:5002/{app_name}",
            timeout=10
        ).json()

    except Exception:
        return jsonify({"error": "Failed to fetch schema or values"}), 500

    # -------------------------------
    # 3. Ask AI to update values
    # -------------------------------
    update_prompt = f"""
You are a configuration management engine.

Rules:
- Return ONLY valid JSON
- Do NOT use markdown
- Do NOT add explanations
- Preserve all unrelated fields
- Follow the schema strictly

Schema:
{json.dumps(schema)}

Current values:
{json.dumps(values)}

User request:
"{user_input}"
"""

    ai_raw_response = call_llm(update_prompt)
    cleaned_response = clean_json(ai_raw_response)

    try:
        updated_values = json.loads(cleaned_response)
    except Exception:
        return jsonify({
            "error": "AI returned invalid JSON",
            "raw_response": ai_raw_response
        }), 500

    # -------------------------------
    # 4. Persist updated values
    # -------------------------------
    try:
        requests.post(
            f"http://values-server:5002/{app_name}",
            json=updated_values,
            timeout=10
        )
    except Exception:
        return jsonify({"error": "Failed to persist updated values"}), 500

    # -------------------------------
    # 5. Final response
    # -------------------------------
    return jsonify({
        "app": app_name,
        "status": "persisted",
        "updated_values": updated_values
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003)
