const taskInput = document.getElementById("task-input");
const addBtn = document.getElementById("add-btn");
const taskList = document.getElementById("task-list");

async function loadTasks() {
  try {
    const res = await fetch("/api/tasks");
    if (!res.ok) throw new Error("Failed to load tasks");
    const tasks = await res.json();
    taskList.innerHTML = "";
    tasks.forEach((task) => renderTask(task));
  } catch (e) {
    taskList.innerHTML = '<li style="color:#999;text-align:center;">Could not load tasks</li>';
  }
}

function renderTask(task) {
  const li = document.createElement("li");
  li.dataset.id = task.id;

  const checkbox = document.createElement("input");
  checkbox.type = "checkbox";
  checkbox.className = "task-checkbox";
  checkbox.checked = task.done;
  checkbox.addEventListener("change", () => toggleTask(task.id));

  if (task.done) li.classList.add("done-row");

  const span = document.createElement("span");
  span.className = "task-title";
  span.textContent = task.title;

  const deleteBtn = document.createElement("button");
  deleteBtn.className = "delete-btn";
  deleteBtn.textContent = "Delete";
  deleteBtn.addEventListener("click", () => deleteTask(task.id));

  li.appendChild(checkbox);
  li.appendChild(span);
  li.appendChild(deleteBtn);
  taskList.appendChild(li);
}

async function addTask() {
  const title = taskInput.value;
  if (!title.trim()) {
    alert("Please enter a task.");
    return;
  }
  const res = await fetch("/api/tasks", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title }),
  });
  if (res.ok) {
    const task = await res.json();
    renderTask(task);
    taskInput.value = "";
  } else {
    const err = await res.json();
    alert(err.error);
  }
}

async function toggleTask(id) {
  const res = await fetch("/api/tasks/" + id, { method: "PATCH" });
  if (res.ok) {
    const task = await res.json();
    const li = taskList.querySelector('li[data-id="' + id + '"]');
    if (li) {
      const checkbox = li.querySelector(".task-checkbox");
      const span = li.querySelector(".task-title");
      checkbox.checked = task.done;
      if (task.done) {
        li.classList.add("done-row");
      } else {
        li.classList.remove("done-row");
      }
    }
  } else {
    const err = await res.json();
    alert(err.error);
  }
}

async function deleteTask(id) {
  const res = await fetch("/api/tasks/" + id, { method: "DELETE" });
  if (res.ok) {
    const li = taskList.querySelector('li[data-id="' + id + '"]');
    if (li) li.remove();
  } else {
    const err = await res.json();
    alert(err.error);
  }
}

addBtn.addEventListener("click", addTask);
taskInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") addTask();
});

loadTasks();
