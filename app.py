from flask import Flask, request, jsonify
from google import genai
from google.genai import types

app = Flask(__name__, static_folder="static", static_url_path="")

@app.get("/")
def home():
    return app.send_static_file("index.html")

@app.post("/simplify")
def simplify():
    text = request.json.get("text", "")[:4000]
    if not text.strip():
        return jsonify(result="Paste a clause first.")
    prompt = ("Explain this insurance clause in plain English as 3 short bullets: "
              "what it means, the catch, what to ask the insurer. "
              "Do not invent amounts or terms.\n\n" + text)
    client = genai.Client(http_options=types.HttpOptions(
        timeout=12000, retry_options=types.HttpRetryOptions(attempts=1)))
    for model in ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]:
        try:
            reply = client.models.generate_content(model=model, contents=prompt)
            return jsonify(result=reply.text.replace("**", ""))
        except Exception as error:
            print(model, error)
    return jsonify(result="The AI is busy. Please try again in a minute.")

if __name__ == "__main__":
    app.run(debug=True)