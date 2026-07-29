import json
import os
import uuid
from datetime import datetime, timezone
from http.server import HTTPServer, SimpleHTTPRequestHandler

TASKS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")


def load_tasks():
    if not os.path.exists(TASKS_FILE):
        return []
    try:
        with open(TASKS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def save_tasks(tasks):
    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2)


def find_task(tasks, task_id):
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


class TodoHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/tasks":
            self.send_api_response(200, load_tasks())
        elif self.path in ("/", "/index.html"):
            self.serve_file("index.html", "text/html")
        elif self.path == "/style.css":
            self.serve_file("style.css", "text/css")
        elif self.path == "/app.js":
            self.serve_file("app.js", "application/javascript")
        else:
            self.send_api_response(404, {"error": "Not found"})

    def do_POST(self):
        if self.path == "/api/tasks":
            body = self.read_body()
            if body is None:
                return
            title = body.get("title", "")
            if not title or not title.strip():
                self.send_api_response(400, {"error": "Title cannot be empty"})
                return
            tasks = load_tasks()
            task = {
                "id": str(uuid.uuid4()),
                "title": title.strip(),
                "done": False,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            tasks.append(task)
            save_tasks(tasks)
            self.send_api_response(201, task)
        else:
            self.send_api_response(404, {"error": "Not found"})

    def do_PATCH(self):
        if self.path.startswith("/api/tasks/"):
            task_id = self.path.split("/")[-1]
            content_length = int(self.headers.get("Content-Length", 0))
            if content_length > 0:
                self.rfile.read(content_length)
            tasks = load_tasks()
            task = find_task(tasks, task_id)
            if not task:
                self.send_api_response(404, {"error": "Task not found"})
                return
            task["done"] = not task["done"]
            save_tasks(tasks)
            self.send_api_response(200, task)
        else:
            self.send_api_response(404, {"error": "Not found"})

    def do_DELETE(self):
        if self.path.startswith("/api/tasks/"):
            task_id = self.path.split("/")[-1]
            tasks = load_tasks()
            task = find_task(tasks, task_id)
            if not task:
                self.send_api_response(404, {"error": "Task not found"})
                return
            tasks = [t for t in tasks if t["id"] != task_id]
            save_tasks(tasks)
            self.send_api_response(200, {"message": "Task deleted"})
        else:
            self.send_api_response(404, {"error": "Not found"})

    def serve_file(self, filename, content_type):
        filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            self.send_response(200)
            self.send_header("Content-Type", f"{content_type}; charset=utf-8")
            self.end_headers()
            self.wfile.write(content.encode("utf-8"))
        except FileNotFoundError:
            self.send_api_response(404, {"error": "File not found"})

    def read_body(self):
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length == 0:
            return {}
        raw = self.rfile.read(content_length)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            self.send_api_response(400, {"error": "Invalid JSON"})
            return None

    def send_api_response(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {format % args}")


if __name__ == "__main__":
    port = 8000
    server = HTTPServer(("localhost", port), TodoHandler)
    print(f"Server running at http://localhost:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()
