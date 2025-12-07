from flask import Blueprint, jsonify, request
from app import db
from app.models import Todo
from dotenv import load_dotenv
import os
# NEW IMPORTS FOR THE UPDATED SDK
from google import genai
from google.genai import types 

load_dotenv()

# The blueprint name must match the import in your _init_.py
routes = Blueprint('routes', __name__)

# --- UPDATED GEMINI FUNCTION ---
def gemini(content):
    """
    Calls the Gemini 2.5 Flash model to analyze the given content 
    with thinking disabled for lower latency.
    """
    try:
        # Client will automatically look for GEMINI_API_KEY environment variable
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY")) 
        
        # We wrap the content and instruction into a single contents list 
        # for a single-turn prompt.
        prompt_contents = [
            content, 
            "Describe the text given to you in a concise, helpful sentence suitable for a to-do list context."
        ]
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt_contents, # Use the list of content/prompt
            config=types.GenerateContentConfig(
                thinking_config=types.ThinkingConfig(thinking_budget=0) # Disables thinking
            ),
        )

        # IMPORTANT: Return the text so the Flask route can use it
        return response.text
        
    except Exception as e:
        # In a real app, you might log this error more carefully
        print(f"Gemini API Error: {e}")
        return f"Error contacting AI: {str(e)}"

# --- NEW ROUTE TO HANDLE GEMINI REQUESTS ---

@routes.route('/ask-gemini', methods=['POST'])
def ask_gemini_route():
    try:
        data = request.get_json()
        task_title = data.get('title')

        if not task_title:
            return jsonify({"error": "Task title is required for Gemini analysis"}), 400

        # Call the modified gemini function
        gemini_response_text = gemini(task_title) 

        # Return the response text as JSON
        return jsonify({"gemini_response": gemini_response_text}), 200
        
    except Exception as e:
        return jsonify({"error": f"Internal Server Error: {str(e)}"}), 500


# --- TEST ROUTE ---
@routes.route('/', methods=['GET'])
def index():
    return jsonify({"message": "API is running successfully!"})

# --- READ ALL (GET) ---
@routes.route('/todos', methods=['GET'])
def get_todos():
    try:
        todos = Todo.query.order_by(Todo.created_at.desc()).all()
        return jsonify([todo.to_dict() for todo in todos]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- CREATE (POST) ---
@routes.route('/todos', methods=['POST'])
def create_todo():
    try:
        data = request.get_json()
        if not data or not data.get('task_name'):
            return jsonify({"error": "Task name is required"}), 400

        new_todo = Todo(
            title=data['task_name'],
            description=data.get('description', '')
        )
        db.session.add(new_todo)
        db.session.commit()
        return jsonify(new_todo.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# --- UPDATE (PUT) ---
@routes.route('/todos/<int:id>', methods=['PUT'])
def update_todo(id):
    try:
        todo = Todo.query.get_or_404(id)
        data = request.get_json()

        if 'title' in data:
            todo.title = data['title']
        if 'description' in data:
            todo.description = data['description']
        if 'is_complete' in data:
            todo.is_complete = data['is_complete']

        db.session.commit()
        return jsonify(todo.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# --- DELETE (DELETE) ---
@routes.route('/todos/<int:id>', methods=['DELETE'])
def delete_todo(id):
    try:
        todo = Todo.query.get_or_404(id)
        db.session.delete(todo)
        db.session.commit()
        return jsonify({"message": "Todo deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500