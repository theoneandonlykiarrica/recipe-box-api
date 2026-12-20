"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

import os
import sqlite3
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from flask import Flask, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()
JWT_SECRET = os.getenv("JWT_SECRET")
print("Loaded JWT_SECRET at startup:", repr(JWT_SECRET))
DATABASE = "recipes.db"

app = Flask(__name__)


def hash_password(plain_password: str) -> str:
    return generate_password_hash(plain_password)


def verify_password(stored_hash: str, candidate_password: str) -> bool:
    return check_password_hash(stored_hash, candidate_password)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
    }


@app.get("/")
def hello():
    return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})


@app.get("/recipes")
def list_recipes():
    rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
    return jsonify([recipe_to_dict(r) for r in rows])


@app.get("/recipes/<int:recipe_id>")
def get_recipe(recipe_id):
    row = get_db().execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(row))


@app.post("/recipes")
def create_recipe():
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return jsonify({"error": "missing or invalid Authorization header"}), 401

    token = auth_header.split(" ", 1)[1]

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "token has expired, please log in again"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "invalid token"}), 401

    user_id = payload.get("sub")
    # (we'll just keep user_id around for now)

    data = request.get_json(silent=True)
    if not data or not data.get("title") or not data.get("ingredients"):
        return jsonify({"error": "title and ingredients are required"}), 400

    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO recipes (title, ingredients, instructions, is_public, user_id)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                data["title"],
                data["ingredients"],
                data.get("instructions", ""),
                1 if data.get("is_public", True) else 0,
                user_id,
            ),
        )

        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409

    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return jsonify(recipe_to_dict(row)), 201


@app.patch("/recipes/<int:recipe_id>")
def update_recipe(recipe_id):
    auth_header = request.headers.get("Authorization", "")

    if not auth_header.startswith("Bearer "):
        return jsonify({
            "error": "missing or invalid Authorization header"
        }), 401

    token = auth_header.split(" ", 1)[1]

    # 1. Authenticate the user
    try:
        payload = jwt.decode(
            token, JWT_SECRET, algorithms=["HS256"]
        )
    except jwt.ExpiredSignatureError:
        return jsonify({
            "error": "token has expired, please log in again"
        }), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "invalid token"}), 401

    # 2. Validate the user ID
    try:
        user_id = int(payload["sub"])
        if user_id <= 0:
            raise ValueError
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "invalid token subject"}), 401

    # 2b. Get role from the verified token
    role = payload.get("role", "user")

    db = get_db()

    # 3. Check recipe existence and ownership
    recipe = db.execute(
        "SELECT * FROM recipes WHERE id = ?",
        (recipe_id,),
    ).fetchone()

    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    is_owner = (recipe["user_id"] == user_id)
    is_admin = (role == "admin")

    if not (is_owner or is_admin):
        return jsonify({"error": "forbidden"}), 403

    # 4. Validate the request body
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({
            "error": "a JSON object is required"
        }), 400

    # 5. Build partial updates
    fields, values = [], []

    for column in ("title", "ingredients", "instructions"):
        if column in data:
            if not isinstance(data[column], str):
                return jsonify({
                    "error": f"{column} must be a string"
                }), 400

            fields.append(f"{column} = ?")
            values.append(data[column])

    if "is_public" in data:
        if not isinstance(data["is_public"], bool):
            return jsonify({
                "error": "is_public must be a boolean"
            }), 400

        fields.append("is_public = ?")
        values.append(int(data["is_public"]))

    if not fields:
        return jsonify({"error": "nothing to update"}), 400

    # 6. Constrain the update by recipe ID only
    values.append(recipe_id)

    try:
        cur = db.execute(
            f"UPDATE recipes SET {', '.join(fields)} "
            "WHERE id = ?",
            values,
        )

        if cur.rowcount == 0:
            db.rollback()
            return jsonify({"error": "recipe not found"}), 404

        row = db.execute(
            "SELECT * FROM recipes WHERE id = ?",
            (recipe_id,),
        ).fetchone()

        db.commit()

    except sqlite3.IntegrityError:
        db.rollback()
        return jsonify({
            "error": "recipe conflicts with a database constraint"
        }), 409

    # 7. Return the updated recipe
    return jsonify(recipe_to_dict(row)), 200


@app.delete("/recipes/<int:recipe_id>")
def delete_recipe(recipe_id):
    auth_header = request.headers.get("Authorization", "")

    if not auth_header.startswith("Bearer "):
        return jsonify({"error": "missing or invalid Authorization header"}), 401

    token = auth_header.split(" ", 1)[1]

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return jsonify({
            "error": "token has expired, please log in again"
        }), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "invalid token"}), 401

    try:
        user_id = int(payload["sub"])
        if user_id <= 0:
            raise ValueError
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "invalid token subject"}), 401

    role = payload.get("role", "user")

    db = get_db()

    recipe = db.execute(
        "SELECT * FROM recipes WHERE id = ?",
        (recipe_id,),
    ).fetchone()

    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    is_owner = (recipe["user_id"] == user_id)
    is_admin = (role == "admin")

    if not (is_owner or is_admin):
        return jsonify({"error": "forbidden"}), 403

    # Admins can delete any recipe, so constrain only by recipe_id
    cur = db.execute(
        "DELETE FROM recipes WHERE id = ?",
        (recipe_id,),
    )

    db.commit()

    if cur.rowcount == 0:
        return jsonify({"error": "recipe not found"}), 404

    return "", 204


@app.route("/debug-hash")
def debug_hash():
    sample_password = "test123!"
    sample_hash = hash_password(sample_password)
    return {
        "hash": sample_hash,
        "correct": verify_password(sample_hash, "test123!"),
        "wrong": verify_password(sample_hash, "wrongpass"),
    }


@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    username = data.get("username") if data else None
    email = data.get("email") if data else None
    password = data.get("password") if data else None

    # Basic required-field check
    if not username or not email or not password:
        return jsonify({"error": "username, email, and password are required"}), 400

    db = get_db()
    password_hash = hash_password(password)

    try:
        db.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "username or email already exists"}), 409

    return (
        jsonify(
            {
                "username": username,
                "email": email,
                # no password, no password_hash in response
            }
        ),
        201,
    )


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    username = data.get("username") if data else None
    password = data.get("password") if data else None

    # Basic required-field check
    if not username or not password:
        return jsonify({"error": "invalid username or password"}), 400

    db = get_db()
    row = db.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()

    if row is None or not verify_password(row["password_hash"], password):
        return jsonify({"error": "invalid login credentials"}), 401

    else:
        user_id = row["id"]

        payload = {
            "sub": str(user_id),
            "exp": datetime.now(timezone.utc) + timedelta(hours=1),
            "role": row["role"]
        }
        print("JWT_SECRET is:", repr(JWT_SECRET))
        token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")

        return jsonify({
            "id": user_id,
            "username": row["username"],
            "token": token,
        }), 200


if __name__ == "__main__":
    app.run(debug=True, port=5001)
