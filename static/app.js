const form = document.querySelector("#user-form");
const usersBody = document.querySelector("#users-body");
const emptyState = document.querySelector("#empty-state");
const count = document.querySelector("#user-count");
const notice = document.querySelector("#notice");
const formTitle = document.querySelector("#form-title");
const submitButton = document.querySelector("#submit-button");
const cancelButton = document.querySelector("#cancel-button");
const passwordInput = document.querySelector("#password");
const passwordHint = document.querySelector("#password-hint");

let editingUserId = null;

function showNotice(message, isError = false) {
  notice.textContent = message;
  notice.classList.toggle("error", isError);
  notice.classList.remove("hidden");
}

async function request(path, options = {}) {
  if (window.location.protocol === "file:") {
    throw new Error(
      "The API is unavailable from a local file. Start FastAPI and open http://127.0.0.1:8000/.",
    );
  }

  const response = await fetch(path, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const message = typeof body.detail === "string" ? body.detail : "Request failed.";
    throw new Error(message);
  }

  if (response.status === 204) {
    return null;
  }
  return response.json();
}

function addCell(row, text) {
  const cell = document.createElement("td");
  cell.textContent = text;
  row.append(cell);
  return cell;
}

function makeActionButton(label, className, action) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = className;
  button.textContent = label;
  button.addEventListener("click", action);
  return button;
}

function renderUsers(users) {
  usersBody.replaceChildren();
  count.textContent = String(users.length);
  emptyState.classList.toggle("hidden", users.length > 0);
  emptyState.textContent = users.length ? "" : "No users yet. Add one using the form above.";

  for (const user of users) {
    const row = document.createElement("tr");
    addCell(row, `${user.firstname} ${user.lastname}`);
    addCell(row, user.emailId);

    const actions = document.createElement("td");
    const buttons = document.createElement("div");
    buttons.className = "row-actions";
    buttons.append(
      makeActionButton("Edit", "small-button", () => startEdit(user)),
      makeActionButton("Delete", "small-button delete", () => removeUser(user)),
    );
    actions.append(buttons);
    row.append(actions);
    usersBody.append(row);
  }
}

async function loadUsers() {
  emptyState.textContent = "Loading users...";
  emptyState.classList.remove("hidden");
  try {
    renderUsers(await request("/api/users"));
  } catch (error) {
    emptyState.textContent = "Could not load users. Check the server and database, then refresh.";
    showNotice(error.message, true);
  }
}

function startEdit(user) {
  editingUserId = user.id;
  form.elements.firstname.value = user.firstname;
  form.elements.lastname.value = user.lastname;
  form.elements.emailId.value = user.emailId;
  passwordInput.value = "";
  passwordInput.required = false;
  passwordHint.textContent = "Leave blank to keep the current password";
  formTitle.textContent = "Edit user";
  submitButton.textContent = "Save changes";
  cancelButton.classList.remove("hidden");
  form.elements.firstname.focus();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function resetForm() {
  editingUserId = null;
  form.reset();
  passwordInput.required = true;
  passwordHint.textContent = "At least 8 characters";
  formTitle.textContent = "Add a user";
  submitButton.textContent = "Add user";
  cancelButton.classList.add("hidden");
}

async function removeUser(user) {
  if (!window.confirm(`Delete ${user.firstname} ${user.lastname}?`)) {
    return;
  }

  try {
    await request(`/api/users/${user.id}`, { method: "DELETE" });
    showNotice("User deleted.");
    await loadUsers();
  } catch (error) {
    showNotice(error.message, true);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  submitButton.disabled = true;
  const formData = new FormData(form);
  const user = {
    firstname: formData.get("firstname").trim(),
    lastname: formData.get("lastname").trim(),
    emailId: formData.get("emailId").trim(),
    password: formData.get("password"),
  };
  if (editingUserId && !user.password) {
    delete user.password;
  }

  try {
    await request(
      editingUserId ? `/api/users/${editingUserId}` : "/api/users",
      {
        method: editingUserId ? "PATCH" : "POST",
        body: JSON.stringify(user),
      },
    );
    showNotice(editingUserId ? "User updated." : "User added.");
    resetForm();
    await loadUsers();
  } catch (error) {
    showNotice(error.message, true);
  } finally {
    submitButton.disabled = false;
  }
});

cancelButton.addEventListener("click", resetForm);
document.querySelector("#refresh-button").addEventListener("click", loadUsers);

if (window.location.protocol === "file:") {
  emptyState.textContent = "Start the FastAPI server to use user management.";
  showNotice(
    "This page is opened from a file. Run uvicorn main:app --reload, then open http://127.0.0.1:8000/ to use CRUD.",
    true,
  );
} else {
  loadUsers();
}
