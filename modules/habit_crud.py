import uuid
from storage.chroma_handler import db
import json


class HabitService:
    """
    Business logic for Habit CRUD operations.
    This layer decides how a habit is created, shaped, validated, and stored.
    """

    @staticmethod
    def create_habit(data: dict):
        """Create a new habit with business rules."""

        # Validate mandatory fields
        required = ["user_id", "habit_name", "frequency"]
        missing = [r for r in required if r not in data or not data[r]]
        if missing:
            return {"status": "error", "message": f"Missing fields: {missing}"}

        habit_id = "HB_" + uuid.uuid4().hex[:10]

        habit_record = {
            "habit_id": habit_id,
            "user_id": data["user_id"],
            "habit_name": data["habit_name"],
            "frequency": data["frequency"],
            "reminder_enabled": False,
            "reminder_time": "",
            "streak": 0,
        }

        # Save to ChromaDB
        db.save(
            habit_id=habit_id,
            document=data["habit_name"],  # simple string document
            metadata=habit_record,
        )

        return {"status": "success", "habit_id": habit_id}

    @staticmethod
    def list_habits(user_id: str):
        """Return all habits belonging to a user."""
        result = db.get_all()

        # result = {"ids": [...], "documents": [...], "metadatas": [...]}
        habits = [
            meta
            for meta in result.get("metadatas", [])
            if meta.get("user_id") == user_id
        ]

        return {"status": "success", "habits": habits}

    @staticmethod
    def update_habit(habit_id: str, updated_data: dict):
        """Update an existing habit."""

        # Fetch all metadata first
        current = db.get_all()

        existing = None
        for meta in current.get("metadatas", []):
            if meta.get("habit_id") == habit_id:
                existing = meta
                break

        if not existing:
            return {"status": "error", "message": "Habit not found"}

        # Update fields
        for key, value in updated_data.items():
            existing[key] = value

        # Persist updated data
        db.update(
            habit_id=habit_id,
            document=existing.get("habit_name", "updated habit"),
            metadata=existing,
        )

        return {"status": "success", "message": "Habit updated"}

    @staticmethod
    def delete_habit(habit_id: str):
        """Delete a habit."""
        db.delete(habit_id)
        return {"status": "success", "message": "Habit deleted"}

    @staticmethod
    def update_reminder(habit_id: str, data: dict):
       """Enable/disable reminder or update reminder time."""

       result = db.get_all()

       target = None
       for meta in result.get("metadatas", []):
           if meta.get("habit_id") == habit_id:
               target = meta
               break

       if not target:
           return {"status": "error", "message": "Habit not found"}

    # ----------------------------
    # FIXED LOGIC (NO CONFLICTS)
    # ----------------------------

    # Case 1: reminder_time is provided
       if "reminder_time" in data:

           time_val = data["reminder_time"]

           if time_val and time_val.strip() != "":
            # time exists → reminder ON
               target["reminder_enabled"] = True
               target["reminder_time"] = time_val
           else:
            # time removed → reminder OFF
               target["reminder_enabled"] = False
               target["reminder_time"] = ""

    # Case 2: manual toggle provided
       elif "reminder_enabled" in data:
           target["reminder_enabled"] = bool(data["reminder_enabled"])

    # Build document string
       habit_name = target.get("habit_name", "habit")

       if target["reminder_enabled"]:
           document_str = f"Reminder for {habit_name} at {target['reminder_time']}"
       else:
           document_str = f"Habit {habit_name} with no active reminder"

       print("Updated habit:", target)

    # Save to ChromaDB
       db.update(
           habit_id=habit_id,
           document=document_str,
           metadata=target
       )

       return {"status": "success", "message": "Reminder updated"}
