import os
from flask import Flask, jsonify, request

app = Flask(__name__)
tasks = []
next_id = 1

PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Todo Cloud</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      font-family: "Segoe UI", Arial, sans-serif;
      background: linear-gradient(135deg, #4f46e5, #06b6d4);
      display: flex;
      justify-content: center;
      align-items: flex-start;
      padding: 40px 16px;
    }
    .card {
      background: #fff;
      width: 100%;
      max-width: 480px;
      border-radius: 16px;
      padding: 28px;
      box-shadow: 0 20px 40px rgba(0, 0, 0, 0.2);
    }
    h1 { margin: 0 0 4px; font-size: 26px; color: #1e1b4b; }
    .sub { margin: 0 0 20px; color: #6b7280; font-size: 14px; }
    .row { display: flex; gap: 8px; margin-bottom: 20px; }
    input[type=text] {
      flex: 1;
      padding: 12px 14px;
      border: 2px solid #e5e7eb;
      border-radius: 10px;
      font-size: 15px;
      outline: none;
    }
    input[type=text]:focus { border-color: #4f46e5; }
    .add {
      background: #4f46e5;
      color: #fff;
      border: none;
      border-radius: 10px;
      padding: 0 18px;
      font-size: 15px;
      font-weight: 600;
      cursor: pointer;
    }
    .add:hover { background: #4338ca; }
    ul { list-style: none; margin: 0; padding: 0; }
    li {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 12px 14px;
      margin-bottom: 8px;
      background: #f9fafb;
      border-radius: 10px;
    }
    li span { flex: 1; color: #111827; }
    li.done span { text-decoration: line-through; color: #9ca3af; }
    li input[type=checkbox] { width: 18px; height: 18px; cursor: pointer; }
    .del {
      background: transparent;
      border: none;
      color: #ef4444;
      font-size: 18px;
      cursor: pointer;
    }
    .del:hover { color: #b91c1c; }
    .empty { text-align: center; color: #9ca3af; padding: 20px 0; }
    .count { margin-top: 12px; font-size: 13px; color: #6b7280; text-align: right; }
    .footer { margin-top: 18px; font-size: 12px; color: #9ca3af; text-align: center; }
  </style>
</head>
<body>
  <div class="card">
    <h1>Ma Todo-list</h1>
    <p class="sub">Application conteneurisée déployée sur le cloud</p>
    <div class="row">
      <input type="text" id="t" placeholder="Nouvelle tâche..." autofocus>
      <button class="add" onclick="add()">Ajouter</button>
    </div>
    <ul id="list"></ul>
    <div class="count" id="count"></div>
    <div class="footer">Flask + Docker + GitHub + Render</div>
  </div>
  <script>
    async function load() {
      const r = await fetch('/api/tasks');
      const tasks = await r.json();
      const list = document.getElementById('list');
      list.innerHTML = '';
      if (tasks.length === 0) {
        list.innerHTML = '<li class="empty" style="display:block;background:none">Aucune tâche pour le moment</li>';
      }
      tasks.forEach(t => {
        const li = document.createElement('li');
        if (t.done) li.className = 'done';

        const cb = document.createElement('input');
        cb.type = 'checkbox';
        cb.checked = t.done;
        cb.onchange = () => toggle(t.id);

        const span = document.createElement('span');
        span.textContent = t.title;

        const del = document.createElement('button');
        del.className = 'del';
        del.textContent = '✕';
        del.onclick = () => remove(t.id);

        li.append(cb, span, del);
        list.appendChild(li);
      });
      const left = tasks.filter(t => !t.done).length;
      document.getElementById('count').textContent =
        tasks.length ? left + ' tâche(s) restante(s)' : '';
    }
    async function add() {
      const i = document.getElementById('t');
      if (!i.value.trim()) return;
      await fetch('/api/tasks', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({title: i.value.trim()})
      });
      i.value = '';
      load();
    }
    async function toggle(id) {
      await fetch('/api/tasks/' + id, {method: 'PATCH'});
      load();
    }
    async function remove(id) {
      await fetch('/api/tasks/' + id, {method: 'DELETE'});
      load();
    }
    document.getElementById('t').addEventListener('keydown', e => {
      if (e.key === 'Enter') add();
    });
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
    task = {"id": next_id, "title": data["title"], "done": False}
    next_id += 1
    tasks.append(task)
    return jsonify(task), 201


@app.route("/api/tasks/<int:task_id>", methods=["PATCH"])
def toggle_task(task_id):
    for t in tasks:
        if t["id"] == task_id:
            t["done"] = not t["done"]
            return jsonify(t)
    return "", 404


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    global tasks
    tasks = [t for t in tasks if t["id"] != task_id]
    return "", 204


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
