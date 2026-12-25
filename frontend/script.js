const API = "http://127.0.0.1:8000";
const $ = (id) => document.getElementById(id);
const form = $("student-form");

let students = [];
let editingId = null;

function notify(message, error = false) {
    $("status").textContent = message;
    $("status").classList.toggle("error", error);
}

// Send requests to FastAPI
async function request(path, method = "GET", data) {
    const options = { method };

    if (data !== undefined) {
        options.headers = { "Content-Type": "application/json" };
        options.body = JSON.stringify(data);
    }

    let response;

    try {
        response = await fetch(API + path, options);
    } catch {
        throw new Error("Backend connect nahi hua. FastAPI server aur CORS check karo.");
    }

    const body = await response.json().catch(() => null);

    if (!response.ok) {
        const detail = body?.detail ?? response.statusText;
        throw new Error(
            `API ${response.status}: ${
                typeof detail === "string" ? detail : JSON.stringify(detail)
            }`
        );
    }

    return body;
}

// GET all students
async function loadStudents() {
    const data = await request("/student");

    if (!data || typeof data !== "object") {
        throw new Error("/student se valid student data nahi mila.");
    }

    if (Array.isArray(data)) {
        students = data.map((student) => ({
            ...student,
            key: String(student.id)
        }));
    } else {
        students = Object.entries(data).map(([key, student]) => ({
            ...student,
            key: key
        }));
    }

    updateStats();
    renderTable();
}

// Dashboard statistics
function updateStats() {
    const marks = students
        .filter((s) => s.marks != null && s.marks !== "")
        .map((s) => Number(s.marks))
        .filter(Number.isFinite);

    $("total").textContent = students.length;

    $("courses").textContent = new Set(
        students.map((s) => s.course).filter(Boolean)
    ).size;

    $("average").textContent = marks.length
        ? (marks.reduce((a, b) => a + b, 0) / marks.length).toFixed(1)
        : "—";

    $("highest").textContent = marks.length
        ? Math.max(...marks)
        : "—";
}

// Display student records
function renderTable() {
    const query = $("search").value.trim().toLowerCase();
    const tbody = $("student-list");
    tbody.replaceChildren();

    const filtered = students.filter((s) =>
        [s.key, s.name, s.course].some((value) =>
            String(value ?? "").toLowerCase().includes(query)
        )
    );

    if (!filtered.length) {
        const cell = tbody.insertRow().insertCell();
        cell.colSpan = 7;
        cell.textContent = "No students found.";
        return;
    }

    for (const student of filtered) {
        const row = tbody.insertRow();

        for (const value of [
            student.key,
            student.name,
            student.age,
            student.course,
            student.marks,
            student.email
        ]) {
            row.insertCell().textContent = value ?? "—";
        }

        const actions = row.insertCell();

        const edit = document.createElement("button");
        edit.textContent = "Edit";
        edit.className = "edit";
        edit.onclick = () => editStudent(student);

        const remove = document.createElement("button");
        remove.textContent = "Delete";
        remove.className = "delete";
        remove.onclick = () => deleteStudent(student);

        actions.append(edit, remove);
    }
}

// Switch between pages
function showPage(page) {
    $("dashboard").hidden = page !== "dashboard";
    $("records").hidden = page !== "students";
    $("form-panel").hidden = page !== "add" && page !== "edit";

    const activePage = page === "edit" ? "students" : page;

    document.querySelectorAll(".nav-link").forEach((button) => {
        button.classList.toggle("active", button.dataset.page === activePage);
    });
}

// Reset form
function resetForm() {
    editingId = null;
    form.reset();
    form.elements.namedItem("id").readOnly = false;
    $("form-title").textContent = "Add Student";
    $("save").textContent = "Save Student";
}

// Fill form for editing
function editStudent(student) {
    resetForm();
    editingId = student.key;

    const idField = form.elements.namedItem("id");
    idField.value = student.key;
    idField.readOnly = true;

    for (const name of ["name", "age", "course", "marks", "email"]) {
        form.elements.namedItem(name).value = student[name] ?? "";
    }

    $("form-title").textContent = "Update Student";
    $("save").textContent = "Update Student";
    notify("");
    showPage("edit");
}

// Refresh data after create, update or delete
async function refreshAfterSave(message) {
    try {
        await loadStudents();
        notify(message);
    } catch (error) {
        notify(`${message} Refresh failed: ${error.message}`, true);
    }
}

// DELETE student
async function deleteStudent(student) {
    if (!confirm(`Delete ${student.name}'s record?`)) return;

    try {
        await request(`/delete/${encodeURIComponent(student.key)}`, "DELETE");
        await refreshAfterSave("Student deleted successfully.");
    } catch (error) {
        notify(error.message, true);
    }
}

// POST new student or PUT existing student
form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const fields = new FormData(form);

    const data = {
        name: fields.get("name").trim(),
        age: Number(fields.get("age")),
        course: fields.get("course").trim(),
        marks: Number(fields.get("marks")),
        email: fields.get("email").trim()
    };

    const isUpdate = editingId !== null;

    const path = isUpdate
        ? `/update/${encodeURIComponent(editingId)}`
        : "/create";

    if (!isUpdate) {
        data.id = fields.get("id").trim();
    }

    $("save").disabled = true;

    try {
        await request(path, isUpdate ? "PUT" : "POST", data);

        resetForm();
        $("search").value = "";
        showPage("students");

        await refreshAfterSave(
            isUpdate
                ? "Student updated successfully."
                : "Student added successfully."
        );
    } catch (error) {
        notify(error.message, true);
    } finally {
        $("save").disabled = false;
    }
});

// Navigation buttons
document.querySelectorAll(".nav-link").forEach((button) => {
    button.onclick = () => {
        resetForm();
        notify("");
        $("search").value = "";
        renderTable();
        showPage(button.dataset.page);
    };
});

// Cancel button
$("cancel").onclick = () => {
    resetForm();
    notify("");
    showPage("students");
};

// Search students
$("search").addEventListener("input", renderTable);

// Load dashboard on startup
showPage("dashboard");

loadStudents().catch((error) => {
    notify(error.message, true);
});