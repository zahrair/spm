const USER_ID = "HBA_101";

let editingHabitId = null;
let selectedReminderHabit = null;

// -----------------------------
// CLOSE ALL MENUS
// -----------------------------
function closeAllMenus() {
    document.querySelectorAll(".dropdown").forEach(m => m.style.display = "none");
}

// -----------------------------
// OPEN ADD HABIT FORM
// -----------------------------
document.getElementById("openAddFormBtn").onclick = () => {
    editingHabitId = null;
    document.getElementById("formTitle").textContent = "Add Habit";

    const form = document.getElementById("habitForm");
    form.classList.remove("hidden");
    form.style.display = "block";
};

// -----------------------------
// CANCEL FORM
// -----------------------------
document.getElementById("cancelFormBtn").onclick = () => {
    const form = document.getElementById("habitForm");
    form.classList.add("hidden");
    form.style.display = "none";
};

// -----------------------------
// SAVE HABIT
// -----------------------------
document.getElementById("saveHabitBtn").onclick = () => {
    const payload = {
        user_id: USER_ID,
        habit_name: document.getElementById("habitName").value,
        frequency: document.getElementById("habitFrequency").value
    };

    let url = "/api/habits/create";
    let method = "POST";

    if (editingHabitId) {
        url = `/api/habits/update/${editingHabitId}`;
        method = "PUT";
    }

    fetch(url, {
        method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
    })
    .then(r => r.json())
    .then(() => {
        loadHabits();

        const form = document.getElementById("habitForm");
        form.classList.add("hidden");
        form.style.display = "none";
    });
};

// -----------------------------
// LOAD HABITS + REMINDERS
// -----------------------------
function loadHabits() {
    fetch(`/api/habits/list/${USER_ID}`)
    .then(r => r.json())
    .then(data => {

        // ==========================================================
        // 1) HABITS LIST
        // ==========================================================
        const container = document.getElementById("habitList");
        container.innerHTML = "";

        if (!data.habits || data.habits.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    No habits yet.<br>
                    Click <b>+ Add New Habit</b> to get started.
                </div>`;
        } else {
            data.habits.forEach(h => {
                const div = document.createElement("div");
                div.className = "habit-item";
div.style.position = "relative";   // 🟢 Required so dropdown sticks to THIS card

div.innerHTML = `
    <span><b>${h.habit_name}</b> (${h.frequency})</span>
    <span class="menu-btn">⋮</span>

    <div class="dropdown">
        <button class="editBtn">Edit</button>
        <button class="deleteBtn">Delete</button>
        <button class="reminderBtn"><i class="fa-solid fa-bell"></i> Reminder</button>
    </div>
`;


                // Dropdown menu
                const menu = document.createElement("div");
                menu.className = "dropdown";
                menu.innerHTML = `
                    <button class="editBtn">Edit</button>
                    <button class="deleteBtn">Delete</button>
                    <button class="reminderBtn"><i class="fa-solid fa-bell"></i> Reminder</button>
                `;
                div.appendChild(menu);

                // Menu toggle
                div.querySelector(".menu-btn").onclick = () => {
                    closeAllMenus();
                    menu.style.display = "flex";
                };

                // Delete habit
                menu.querySelector(".deleteBtn").onclick = () => {
                    fetch(`/api/habits/delete/${h.habit_id}`, { method: "DELETE" })
                        .then(() => loadHabits());
                };

                // Edit habit
                menu.querySelector(".editBtn").onclick = () => {
                    editingHabitId = h.habit_id;

                    document.getElementById("habitName").value = h.habit_name;
                    document.getElementById("habitFrequency").value = h.frequency;
                    document.getElementById("formTitle").textContent = "Edit Habit";

                    const form = document.getElementById("habitForm");
                    form.classList.remove("hidden");
                    form.style.display = "block";

                    menu.style.display = "none";
                };

                // Open Reminder Modal
                menu.querySelector(".reminderBtn").onclick = () => {
                    closeAllMenus();
                    selectedReminderHabit = h.habit_id;

                    document.getElementById("reminderToggle").checked = h.reminder_enabled;
                    document.getElementById("reminderTime").value = h.reminder_time || "";

                    document.getElementById("habitForm").style.display = "none";
                    document.getElementById("habitForm").classList.add("hidden");

                    document.getElementById("reminderModal").classList.remove("hidden");
                };

                container.appendChild(div);
            });
        }

        // ==========================================================
        // 2) REMINDERS LIST (⭐ IMPROVED — UI CARDS)
        // ==========================================================
        const remBox = document.getElementById("reminderList");
        remBox.innerHTML = "";

        if (data.reminders.length === 0) {
            remBox.innerHTML = `
                <div class="empty-state">
                    No reminders set yet.
                </div>
            `;
        } else {
            data.reminders.forEach(r => {
                const item = document.createElement("div");
                
                // 🟢 CHANGED — better UI card style
                item.className = "reminder-item";

                item.innerHTML = `
                    <div class="reminder-left">
                        <b>${r.habit_name}</b>
                        <div class="reminder-time">Time: ${r.reminder_time}</div>
                    </div>

                    <div class="reminder-actions">
                        <!-- 🟢 CHANGED — toggle -->
                        <label class="switch">
                            <input 
                                type="checkbox" 
                                class="toggleReminder" 
                                ${r.reminder_enabled ? "checked" : ""} 
                                data-id="${r.habit_id}"
                                data-time="${r.reminder_time}"
                            >

                            <span class="slider round"></span>
                        </label>

                        <!-- 🟢 CHANGED — delete button -->
                        <i class="fa-solid fa-trash delete-btn" data-id="${r.habit_id}"></i>
                    </div>
                `;

                remBox.appendChild(item);
            });

            // Attach ON/OFF toggle and delete logic
            attachReminderEvents();   // 🟢 CHANGED
        }

    });
}

// -----------------------------
// 🟢 CHANGED — ENABLE/DISABLE/DELETE REMINDERS
// -----------------------------
function attachReminderEvents() {

    // 🟢 FIXED — ENABLE / DISABLE WITHOUT DELETING
    document.querySelectorAll(".toggleReminder").forEach(t => {
        t.addEventListener("change", async function () {
            const habitId = this.dataset.id;
            const enabled = this.checked;

            // Keep the original reminder_time — do NOT remove it
            const currentTime = this.dataset.time;   // 🟢 GET ORIGINAL TIME

            await fetch(`/api/habits/reminder/${habitId}`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    reminder_enabled: enabled,   // turn ON / OFF
                    reminder_time: currentTime   // always keep same time
                })
            });

            loadHabits();
        });
    });

    // 🗑 Delete reminder
    document.querySelectorAll(".delete-btn").forEach(btn => {
        btn.addEventListener("click", async function () {
            const habitId = this.dataset.id;

            await fetch(`/api/habits/reminder/${habitId}`, {
                method: "PUT",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({
                    reminder_enabled: false,
                    reminder_time: ""   // delete time = delete reminder
                })
            });

            loadHabits();
        });
    });
}


// Load habits
window.onload = loadHabits;

// -----------------------------
// SAVE REMINDER
// -----------------------------
document.getElementById("saveReminderBtn").onclick = () => {
    const payload = {
        reminder_enabled: document.getElementById("reminderToggle").checked,
        reminder_time: document.getElementById("reminderTime").value
    };

    fetch(`/api/habits/reminder/${selectedReminderHabit}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
    })
    .then(r => r.json())
    .then(() => {
        document.getElementById("reminderModal").classList.add("hidden");
        loadHabits();
    });
};

// -----------------------------
// CLOSE REMINDER MODAL
// -----------------------------
document.getElementById("closeReminderBtn").onclick = () => {
    document.getElementById("reminderModal").classList.add("hidden");
};


// ------------------------------
// POPUP NOTIFICATION SYSTEM
// ------------------------------
function showPopup(message) {
    const popup = document.getElementById("popupContainer");
    const popupMsg = document.getElementById("popupMessage");

    popupMsg.textContent = message;
    popup.classList.remove("hidden");

    setTimeout(() => popup.classList.add("show"), 10);

    setTimeout(() => {
        popup.classList.remove("show");
        setTimeout(() => popup.classList.add("hidden"), 400);
    }, 5000);
}

// ------------------------------
// POLL BACKEND FOR REMINDERS
// ------------------------------
async function pollNotifications() {
    try {
        const res = await fetch(`/api/notifications`);
        const data = await res.json();

        if (data.notifications && data.notifications.length > 0) {
            data.notifications.forEach(msg => showPopup(msg));
        }
    } catch (err) {
        console.log("Notification poll error:", err);
    }
}

// Poll every 5s
setInterval(pollNotifications, 5000);

