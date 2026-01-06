# flask_server.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import base64
import numpy as np
import cv2
from google import generativeai as genai

# --- Gemini Configuration ---
API_KEY = "AIzaSyD2eKhcIIS33G7uuvjA3VkI93bun_aELvQ"
genai.configure(api_key=API_KEY)
MODEL = "gemini-1.5-flash"

# --- Timetable & Location Data ---
timetable_data = """[DATA START]
(Monday to Saturday timetable content...)
[DATA END]"""

location_data = """[LOCATION START]
- "Where is LT1?" → "LT1 is in the ground floor near the boys washroom."
(etc.)
[LOCATION END]"""

# --- Flask App Setup ---
app = Flask(__name__)
CORS(app)

# --- Gemini Route ---
@app.route('/gemini', methods=['POST'])
def generate_response():
    try:
        data = request.get_json()
        prompt = data.get("prompt", "")
        if not prompt:
            return jsonify({"error": "Prompt is required"}), 400

        full_prompt = f"""
        You are a personal assistant...
        Timetable: {timetable_data}
        Locations: {location_data}
        User Query: {prompt}
        """

        model = genai.GenerativeModel(MODEL)
        response = model.generate_content(full_prompt)
        return jsonify({"text": response.text or "No response generated."})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- Face Recognition ---
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read('trainer/trainer.yml')
faceCascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
names = {1: "Vansh", 2: "sir"}

@app.route("/recognize", methods=["POST"])
def recognize():
    try:
        data = request.json["image"]
        image_data = base64.b64decode(data.split(",")[1])
        npimg = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(npimg, cv2.IMREAD_COLOR)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = faceCascade.detectMultiScale(gray, 1.2, 5)

        result_name = "Unknown"
        for (x, y, w, h) in faces:
            id_, confidence = recognizer.predict(gray[y:y+h, x:x+w])
            if confidence < 100:
                result_name = names.get(id_, "Unknown")
            break

        return jsonify({"name": result_name})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- Start Flask ---
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
