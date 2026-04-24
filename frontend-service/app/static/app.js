const taskForm = document.getElementById("task-form");
const taskList = document.getElementById("task-list");
const refreshButton = document.getElementById("refresh-button");
const formStatus = document.getElementById("form-status");
const template = document.getElementById("task-card-template");

function formatDate(value) {
  if (!value) {
    return "Not assigned";
  }

  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

function renderEmptyState(message) {
  taskList.innerHTML = `<div class="empty-state">${message}</div>`;
}

function buildMetaRow(label, value) {
  const wrapper = document.createElement("div");
  const term = document.createElement("dt");
  const detail = document.createElement("dd");
  term.textContent = label;
  detail.textContent = value;
  wrapper.append(term, detail);
  return wrapper;
}

function renderTasks(tasks) {
  taskList.innerHTML = "";

  if (!tasks.length) {
    renderEmptyState("No tasks yet. Submit the first mission request.");
    return;
  }

  tasks.forEach((task) => {
    const fragment = template.content.cloneNode(true);
    fragment.querySelector(".task-id").textContent = task.id.slice(0, 8);
    fragment.querySelector(".decision-label").textContent = task.decision_reason;

    const pill = fragment.querySelector(".decision-pill");
    pill.textContent = task.decision;
    pill.dataset.decision = task.decision;

    const meta = fragment.querySelector(".task-meta");
    meta.append(
      buildMetaRow("Location", `${task.latitude.toFixed(4)}, ${task.longitude.toFixed(4)}`),
      buildMetaRow("Priority", task.priority),
      buildMetaRow("Requested", formatDate(task.requested_for)),
      buildMetaRow("Window Start", formatDate(task.scheduled_window_start)),
      buildMetaRow("Window End", formatDate(task.scheduled_window_end)),
      buildMetaRow("Created", formatDate(task.created_at)),
    );

    taskList.append(fragment);
  });
}

async function loadTasks() {
  try {
    const response = await fetch("/api/tasks");
    if (!response.ok) {
      throw new Error("Task list could not be loaded.");
    }

    const tasks = await response.json();
    renderTasks(tasks);
  } catch (error) {
    renderEmptyState(error.message);
  }
}

async function submitTask(event) {
  event.preventDefault();
  formStatus.textContent = "Submitting task...";

  const formData = new FormData(taskForm);
  const requestedFor = new Date(formData.get("requested_for")).toISOString();

  const payload = {
    latitude: Number(formData.get("latitude")),
    longitude: Number(formData.get("longitude")),
    priority: formData.get("priority"),
    requested_for: requestedFor,
  };

  try {
    const response = await fetch("/api/tasks", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    const body = await response.json();
    if (!response.ok) {
      throw new Error(body.detail || "Task submission failed.");
    }

    formStatus.textContent = `Task ${body.id.slice(0, 8)} created with decision ${body.decision}.`;
    taskForm.reset();
    await loadTasks();
  } catch (error) {
    formStatus.textContent = error.message;
  }
}

taskForm.addEventListener("submit", submitTask);
refreshButton.addEventListener("click", loadTasks);

loadTasks();
