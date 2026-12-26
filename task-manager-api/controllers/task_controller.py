from flask import jsonify, request

from models.category import Category
from models.task import Task
from models.user import User
from services.notification_service import NotificationService
from utils.helpers import (
    DEFAULT_PRIORITY,
    MAX_TITLE_LENGTH,
    MIN_TITLE_LENGTH,
    VALID_STATUSES,
    parse_date,
    process_task_data,
)

notification_service = NotificationService()


def _task_list_item(task):
    data = task.to_dict()
    data["overdue"] = task.is_overdue()
    data["user_name"] = task.user.name if task.user else None
    data["category_name"] = task.category.name if task.category else None
    return data


def list_tasks():
    tasks = Task.list_all()
    return jsonify([_task_list_item(task) for task in tasks]), 200


def get_task(task_id):
    task = Task.get_by_id(task_id)
    if not task:
        return jsonify({"error": "Task não encontrada"}), 404
    data = task.to_dict()
    data["overdue"] = task.is_overdue()
    return jsonify(data), 200


def create_task():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Dados inválidos"}), 400

    title = data.get("title")
    if not title:
        return jsonify({"error": "Título é obrigatório"}), 400
    if len(title) < MIN_TITLE_LENGTH:
        return jsonify({"error": "Título muito curto"}), 400
    if len(title) > MAX_TITLE_LENGTH:
        return jsonify({"error": "Título muito longo"}), 400

    status = data.get("status", "pending")
    priority = data.get("priority", DEFAULT_PRIORITY)
    user_id = data.get("user_id")
    category_id = data.get("category_id")
    due_date = data.get("due_date")
    tags = data.get("tags")
    if tags is not None:
        processed, error = process_task_data({"tags": tags})
        if error:
            return jsonify({"error": error}), 400
        tags = processed.get("tags")

    if status not in VALID_STATUSES:
        return jsonify({"error": "Status inválido"}), 400
    if priority < 1 or priority > 5:
        return jsonify({"error": "Prioridade deve ser entre 1 e 5"}), 400
    if user_id and not User.get_by_id(user_id):
        return jsonify({"error": "Usuário não encontrado"}), 404
    if category_id and not Category.get_by_id(category_id):
        return jsonify({"error": "Categoria não encontrada"}), 404

    parsed_due_date = None
    if due_date:
        parsed_due_date = parse_date(due_date)
        if not parsed_due_date:
            return jsonify({"error": "Formato de data inválido. Use YYYY-MM-DD"}), 400

    try:
        task = Task.create(
            {
                "title": title,
                "description": data.get("description", ""),
                "status": status,
                "priority": priority,
                "user_id": user_id,
                "category_id": category_id,
                "due_date": parsed_due_date,
                "tags": tags,
            }
        )
        if user_id:
            user = User.get_by_id(user_id)
            if user:
                notification_service.notify_task_assigned(user, task)
        return jsonify(task.to_dict()), 201
    except Exception:
        return jsonify({"error": "Erro ao criar task"}), 500


def update_task(task_id):
    task = Task.get_by_id(task_id)
    if not task:
        return jsonify({"error": "Task não encontrada"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "Dados inválidos"}), 400

    if "title" in data:
        if len(data["title"]) < MIN_TITLE_LENGTH:
            return jsonify({"error": "Título muito curto"}), 400
        if len(data["title"]) > MAX_TITLE_LENGTH:
            return jsonify({"error": "Título muito longo"}), 400
        task.title = data["title"]

    if "description" in data:
        task.description = data["description"]

    if "status" in data:
        if data["status"] not in VALID_STATUSES:
            return jsonify({"error": "Status inválido"}), 400
        task.status = data["status"]

    if "priority" in data:
        if data["priority"] < 1 or data["priority"] > 5:
            return jsonify({"error": "Prioridade deve ser entre 1 e 5"}), 400
        task.priority = data["priority"]

    if "user_id" in data:
        if data["user_id"] and not User.get_by_id(data["user_id"]):
            return jsonify({"error": "Usuário não encontrado"}), 404
        task.user_id = data["user_id"]

    if "category_id" in data:
        if data["category_id"] and not Category.get_by_id(data["category_id"]):
            return jsonify({"error": "Categoria não encontrada"}), 404
        task.category_id = data["category_id"]

    if "due_date" in data:
        if data["due_date"]:
            parsed = parse_date(data["due_date"])
            if not parsed:
                return jsonify({"error": "Formato de data inválido"}), 400
            task.due_date = parsed
        else:
            task.due_date = None

    if "tags" in data:
        processed, error = process_task_data({"tags": data["tags"]})
        if error:
            return jsonify({"error": error}), 400
        task.tags = processed.get("tags")

    try:
        task.save()
        return jsonify(task.to_dict()), 200
    except Exception:
        return jsonify({"error": "Erro ao atualizar"}), 500


def delete_task(task_id):
    task = Task.get_by_id(task_id)
    if not task:
        return jsonify({"error": "Task não encontrada"}), 404
    try:
        task.delete()
        return jsonify({"message": "Task deletada com sucesso"}), 200
    except Exception:
        return jsonify({"error": "Erro ao deletar"}), 500


def search_tasks():
    query = request.args.get("q", "")
    status = request.args.get("status", "")
    priority = request.args.get("priority", "")
    user_id = request.args.get("user_id", "")

    parsed_priority = None
    parsed_user_id = None
    try:
        if priority:
            parsed_priority = int(priority)
        if user_id:
            parsed_user_id = int(user_id)
    except ValueError:
        return jsonify({"error": "Parâmetro inválido"}), 400

    tasks = Task.search(query, status, parsed_priority, parsed_user_id)
    return jsonify([task.to_dict() for task in tasks]), 200


def task_stats():
    return jsonify(Task.stats()), 200
