from flask import Flask, render_template, request, jsonify
from modules.habit_crud import HabitService
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
from storage.chroma_handler import db
from win10toast import ToastNotifier

# ----------------------------
# GLOBALS
# ----------------------------
notifier = ToastNotifier()
pending_notifications = []   # For frontend popups

app = Flask(__name__)


# -------------------------------
# FRONTEND PAGE
# -------------------------------
@app.route("/")
def home():
    return render_template("index.html")


# -------------------------------
# CREATE HABIT
# -------------------------------
@app.route("/api/habits/create", methods=["POST"])
def create_habit():
    data = request.get_json()
    result = HabitService.create_habit(data)
    return jsonify(result)


# -------------------------------
# LIST HABITS
# -------------------------------
@app.route("/api/habits/list/<user_id>", methods=["GET"])
def list_habits(user_id):
    result = HabitService.list_habits(user_id)

    reminders = [
        h for h in result["habits"]
        if h.get("reminder_time")
    ]

    return jsonify({
        "habits": result["habits"],
        "reminders": reminders
    })


# -------------------------------
# UPDATE HABIT
# -------------------------------
@app.route("/api/habits/update/<habit_id>", methods=["PUT"])
def update_habit(habit_id):
    data = request.get_json()
    result = HabitService.update_habit(habit_id, data)
    return jsonify(result)


# -------------------------------
# DELETE HABIT
# -------------------------------
@app.route("/api/habits/delete/<habit_id>", methods=["DELETE"])
def delete_habit(habit_id):
    result = HabitService.delete_habit(habit_id)
    return jsonify(result)


# -------------------------------
# UPDATE REMINDER
# -------------------------------
@app.route("/api/habits/reminder/<habit_id>", methods=["PUT"])
def update_reminder(habit_id):
    data = request.get_json()
    
    # Convert 05:00 PM → 17:00
    if "reminder_time" in data and data["reminder_time"]:
        raw = data["reminder_time"].strip()   # "05:00 PM"
        try:
            dt = datetime.strptime(raw, "%I:%M %p")
            data["reminder_time"] = dt.strftime("%H:%M")  # "17:00"
        except:
            pass

    result = HabitService.update_reminder(habit_id, data)
    return jsonify(result)


# -------------------------------
# FRONTEND NOTIFICATION API
# -------------------------------
@app.route("/api/notifications", methods=["GET"])
def get_notifications():
    global pending_notifications

    if pending_notifications:
        msgs = pending_notifications.copy()
        pending_notifications = []
        return jsonify({"notifications": msgs})

    return jsonify({"notifications": []})


# -------------------------------
# BACKGROUND REMINDER CHECKER
# -------------------------------
def check_reminders():
    global pending_notifications

    print("⏳ Scheduler running...")

    data = db.get_all()
    if not data:
        print("No habits found.")
        return

    now_str = datetime.now().strftime("%H:%M")
    print("Current time:", now_str)

    for habit in data.get("metadatas", []):
        print("Checking habit:", habit.get("habit_name"))
        print("Habit reminder time:", habit.get("reminder_time"))
        print("Reminder enabled:", habit.get("reminder_enabled"))

        if habit.get("reminder_enabled") and habit.get("reminder_time") == now_str:

            message = f"{habit['habit_name']} at {now_str}"

            # Push Windows toast notification
            notifier.show_toast(
                "Habit Reminder",
                message,
                duration=5,
                threaded=True
            )
            print("🔔 Windows Toast Sent:", message)

            # Add popup for frontend
            pending_notifications.append(
                f"Reminder: {habit['habit_name']} at {now_str}"
            )
            print("🔵 Added popup notification.")


# -------------------------------
# RUN SERVER
# -------------------------------
if __name__ == "__main__":

    # Background scheduler - check every 10 seconds
    scheduler = BackgroundScheduler()
    scheduler.add_job(func=check_reminders, trigger="interval", seconds=10)
    scheduler.start()

    print("🚀 Flask server starting with scheduler enabled...")

    app.run(debug=True, use_reloader=False)
