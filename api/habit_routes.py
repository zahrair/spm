from flask import Blueprint, request, jsonify
from modules.habit_crud import HabitService

habit_api = Blueprint("habit_api", __name__)


@habit_api.route("/create", methods=["POST"])
def create_habit():
    try:
        data = request.get_json()
        result = HabitService.create_habit(data)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@habit_api.route("/list/<user_id>", methods=["GET"])
def list_habits(user_id):
    try:
        result = HabitService.list_habits(user_id)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@habit_api.route("/update/<habit_id>", methods=["PUT"])
def update_habit(habit_id):
    try:
        data = request.get_json()
        result = HabitService.update_habit(habit_id, data)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@habit_api.route("/delete/<habit_id>", methods=["DELETE"])
def delete_habit(habit_id):
    try:
        result = HabitService.delete_habit(habit_id)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
