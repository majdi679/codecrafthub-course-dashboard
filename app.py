from flask import Flask, request, jsonify
from datetime import datetime
import json
import os

app = Flask(__name__)

# Configuration
DATA_FILE = "courses.json"
ALLOWED_STATUSES = {"Not Started", "In Progress", "Completed"}

def ensure_data_file():
    """Create courses.json if it doesn't exist."""
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)

def load_courses():
    """Load courses from the JSON file."""
    ensure_data_file()
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, FileNotFoundError):
        return []

def save_courses(courses):
    """Save the course list back to the JSON file."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(courses, f, indent=2)

def next_id(courses):
    """Calculate the next available ID."""
    if not courses:
        return 1
    return max(c.get("id", 0) for c in courses) + 1

# --- API Endpoints ---

@app.route("/api/courses", methods=["GET"])
def get_courses():
    """GET all courses."""
    return jsonify(load_courses()), 200

@app.route("/api/courses", methods=["POST"])
def create_course():
    """POST a new course."""
    try:
        data = request.get_json(force=True)
    except:
        return jsonify({"error": "Invalid JSON"}), 400

    # Validation
    required = ["name", "description", "target_date", "status"]
    missing = [field for field in required if field not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400
    
    if data["status"] not in ALLOWED_STATUSES:
        return jsonify({"error": "Invalid status. Use: Not Started, In Progress, or Completed"}), 400

    courses = load_courses()
    new_course = {
        "id": next_id(courses),
        "name": data["name"],
        "description": data["description"],
        "target_date": data["target_date"],
        "status": data["status"],
        "created_at": datetime.utcnow().isoformat() + "Z"
    }
    
    courses.append(new_course)
    save_courses(courses)
    return jsonify(new_course), 201

@app.route("/api/courses/<int:course_id>", methods=["GET"])
def get_course(course_id):
    """GET a specific course by ID."""
    courses = load_courses()
    course = next((c for c in courses if c["id"] == course_id), None)
    if not course:
        return jsonify({"error": "Course not found"}), 404
    return jsonify(course), 200

@app.route("/api/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id):
    """PUT (Update) a specific course."""
    data = request.get_json(force=True)
    courses = load_courses()
    course = next((c for c in courses if c["id"] == course_id), None)
    
    if not course:
        return jsonify({"error": "Course not found"}), 404

    course.update({
        "name": data.get("name", course["name"]),
        "description": data.get("description", course["description"]),
        "target_date": data.get("target_date", course["target_date"]),
        "status": data.get("status", course["status"])
    })
    
    save_courses(courses)
    return jsonify(course), 200

@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):
    """DELETE a specific course."""
    courses = load_courses()
    original_len = len(courses)
    courses = [c for c in courses if c["id"] != course_id]
    
    if len(courses) == original_len:
        return jsonify({"error": "Course not found"}), 404
        
    save_courses(courses)
    return jsonify({"message": "Course deleted"}), 200

if __name__ == "__main__":
    # Start the Flask development server
    app.run(debug=True, host="0.0.0.0", port=5000)