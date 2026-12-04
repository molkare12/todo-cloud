import os
from flask import Flask, jsonify, request

app = Flask(__name__)
tasks = []
next_id = 1

PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <title>Todo Cloud</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 500px; margin: 40px auto; }
    li { margin: 8px 0; }
    button { margin-left: 8px; }
  </style>
</head>
<body>
  <h1>Ma Todo-list (Cloud)</h1>
  <input id="t" placeholder="Nouvelle tâche">
  <button onclick="add()">Ajouter</button>
  <ul id="list"></ul>
  <script>
    async function load() {
      const r = await fetch('/api/tasks');
      const t = await r.json();
      document.getElementById('list').innerHTML = t.map(x =>
        `<li>${x.title} <button onclick="del(${x.id})">Supprimer</button></li>`
      ).join('');
    }
    async function add() {
      const i = document.getElementById('t');
      if (!i.value) return;
      await fetch('/api/tasks', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({title: i.value})
      });
      i.value = '';
      load();
    }
    async function del(id) {
      await fetch('/api/tasks/' + id, {method: 'DELETE'});
      load();
    }
    load();
  </script>
</body>
</html>"""


@app.route("/")
def index():
    return PAGE


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    return jsonify(tasks)


@app.route("/api/tasks", methods=["POST"])
def add_task():
    global next_id
    data = request.get_json()
    task = {"id": next_id, "title": data["title"]}
    next_id += 1
    tasks.append(task)
    return jsonify(task), 201


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    global tasks
    tasks = [t for t in tasks if t["id"] != task_id]
    return "", 204


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
