from flask import jsonify, request

from models.category import Category
from models.task import Task
from models.user import User
from utils.datetime_utils import utc_now
from utils.helpers import DEFAULT_COLOR, calculate_percentage


def summary_report():
    total_tasks = Task.count()
    total_users = len(User.list_all())
    total_categories = len(Category.list_all())

    pending = Task.count_by_status("pending")
    in_progress = Task.count_by_status("in_progress")
    done = Task.count_by_status("done")
    cancelled = Task.count_by_status("cancelled")

    priorities = {
        "critical": Task.count_by_priority(1),
        "high": Task.count_by_priority(2),
        "medium": Task.count_by_priority(3),
        "low": Task.count_by_priority(4),
        "minimal": Task.count_by_priority(5),
    }

    now = utc_now()
    overdue_list = []
    for task in Task.list_all():
        if task.is_overdue():
            overdue_list.append(
                {
                    "id": task.id,
                    "title": task.title,
                    "due_date": str(task.due_date),
                    "days_overdue": (now - task.due_date).days,
                }
            )

    users = User.list_all()
    user_stats = []
    for user in users:
        total = len(user.tasks)
        completed = sum(1 for task in user.tasks if task.status == "done")
        user_stats.append(
            {
                "user_id": user.id,
                "user_name": user.name,
                "total_tasks": total,
                "completed_tasks": completed,
                "completion_rate": calculate_percentage(completed, total),
            }
        )

    return jsonify(
        {
            "generated_at": str(now),
            "overview": {
                "total_tasks": total_tasks,
                "total_users": total_users,
                "total_categories": total_categories,
            },
            "tasks_by_status": {
                "pending": pending,
                "in_progress": in_progress,
                "done": done,
                "cancelled": cancelled,
            },
            "tasks_by_priority": priorities,
            "overdue": {
                "count": len(overdue_list),
                "tasks": overdue_list,
            },
            "recent_activity": {
                "tasks_created_last_7_days": Task.recent_created_count(),
                "tasks_completed_last_7_days": Task.recent_done_count(),
            },
            "user_productivity": user_stats,
        }
    ), 200


def user_report(user_id):
    user = User.get_by_id(user_id)
    if not user:
        return jsonify({"error": "Usuário não encontrado"}), 404

    tasks = Task.list_by_user(user_id)
    total = len(tasks)
    done = pending = in_progress = cancelled = overdue = high_priority = 0

    for task in tasks:
        if task.status == "done":
            done += 1
        elif task.status == "pending":
            pending += 1
        elif task.status == "in_progress":
            in_progress += 1
        elif task.status == "cancelled":
            cancelled += 1
        if task.priority <= 2:
            high_priority += 1
        if task.is_overdue():
            overdue += 1

    return jsonify(
        {
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
            },
            "statistics": {
                "total_tasks": total,
                "done": done,
                "pending": pending,
                "in_progress": in_progress,
                "cancelled": cancelled,
                "overdue": overdue,
                "high_priority": high_priority,
                "completion_rate": calculate_percentage(done, total),
            },
        }
    ), 200


def list_categories():
    categories = Category.list_all()
    result = []
    for category in categories:
        data = category.to_dict()
        data["task_count"] = len(category.tasks)
        result.append(data)
    return jsonify(result), 200


def create_category():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Dados inválidos"}), 400

    name = data.get("name")
    if not name:
        return jsonify({"error": "Nome é obrigatório"}), 400

    try:
        category = Category.create(
            name,
            data.get("description", ""),
            data.get("color", DEFAULT_COLOR),
        )
        return jsonify(category.to_dict()), 201
    except Exception:
        return jsonify({"error": "Erro ao criar categoria"}), 500


def update_category(cat_id):
    category = Category.get_by_id(cat_id)
    if not category:
        return jsonify({"error": "Categoria não encontrada"}), 404

    data = request.get_json() or {}
    if "name" in data:
        category.name = data["name"]
    if "description" in data:
        category.description = data["description"]
    if "color" in data:
        category.color = data["color"]

    try:
        category.save()
        return jsonify(category.to_dict()), 200
    except Exception:
        return jsonify({"error": "Erro ao atualizar"}), 500


def delete_category(cat_id):
    category = Category.get_by_id(cat_id)
    if not category:
        return jsonify({"error": "Categoria não encontrada"}), 404

    try:
        category.delete()
        return jsonify({"message": "Categoria deletada"}), 200
    except Exception:
        return jsonify({"error": "Erro ao deletar"}), 500
