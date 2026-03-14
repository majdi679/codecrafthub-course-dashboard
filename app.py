from flask import Flask, request, jsonify
from datetime import datetime
import json
import os

app = Flask(__name__)

DATA_FILE = "courses.json"

def load_courses():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f: json.dump([], f)
    try:
        with open(DATA_FILE, "r") as f: return json.load(f)
    except: return []

def save_courses(courses):
    with open(DATA_FILE, "w") as f: json.dump(courses, f, indent=2)

@app.route('/')
def index():
    try:
        with open("course.html", "r") as f: return f.read()
    except FileNotFoundError:
        return "course.html not found!", 404

@app.route("/api/courses", methods=["GET"])
def get_courses():
    return jsonify(load_courses())

@app.route("/api/courses", methods=["POST"])
def create_course():
    data = request.get_json(force=True)
    courses = load_courses()
    new_course = {
        "id": max([c['id'] for c in courses] + [0]) + 1,
        "name": data["name"],
        "description": data["description"],
        "target_date": data["target_date"],
        "status": data["status"],
        "created_at": datetime.now().strftime("%Y-%m-%d")
    }
    courses.append(new_course)
    save_courses(courses)
    return jsonify(new_course), 201

@app.route("/api/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id):
    data = request.get_json(force=True)
    courses = load_courses()
    course = next((c for c in courses if c["id"] == course_id), None)
    if not course: return jsonify({"error": "Not found"}), 404
    course.update(data)
    save_courses(courses)
    return jsonify(course)

@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):
    courses = load_courses()
    updated = [c for c in courses if c["id"] != course_id]
    save_courses(updated)
    return jsonify({"message": "Deleted"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
