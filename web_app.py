from flask import Flask, render_template, request, jsonify
import json
import ollama
import os

app = Flask(__name__)

# Load recipes dataset
DATA_PATH = os.path.join("data", "recipes.json")
if os.path.exists(DATA_PATH):
    with open(DATA_PATH, "r") as f:
        recipes = json.load(f)
else:
    recipes = []

# --- Function to search recipe from local JSON file ---
def find_recipe(query):
    query = query.lower()
    matches = []
    for recipe in recipes:
        if query in recipe["name"].lower() or query in recipe["category"].lower():
            matches.append(recipe)
    return matches


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/chat', methods=['POST'])
def chat():
    user_input = request.json['message']

    # First check if it matches any recipe in our JSON
    local_recipes = find_recipe(user_input)
    if local_recipes:
        recipe = local_recipes[0]
        response = f"🍽️ Here's the recipe for **{recipe['name']}**:\n\n"
        response += "**Ingredients:**\n" + "\n".join(f"- {i}" for i in recipe["ingredients"])
        response += "\n\n**Steps:**\n" + "\n".join(f"{idx+1}. {s}" for idx, s in enumerate(recipe["steps"]))
        return jsonify({"reply": response})

    # If no match found, ask Ollama model
    try:
        ollama_response = ollama.chat(
            model="llama3.2:1b",
            messages=[{"role": "user", "content": user_input}]
        )
        reply = ollama_response['message']['content']
    except Exception as e:
        reply = f"⚠️ Error contacting model: {str(e)}"

    return jsonify({"reply": reply})


if __name__ == '__main__':
    app.run(debug=True)
