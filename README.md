# Recipe Box API

A small, working Flask + SQLite API for keeping recipes. Full CRUD, clean
status codes - and **no authentication at all**. Anyone who can reach it can
read, change, or delete anything. In BE104 you fix that: real users, hashed
passwords, JSON Web Tokens, ownership rules, and middleware.

## Run it

```
python3 init_db.py
python3 app.py
```

Requires Python 3.10+ and Flask (`pip install -r requirements.txt`).

## Try it

```
curl http://127.0.0.1:5001/recipes
curl http://127.0.0.1:5001/recipes/1
curl -X POST http://127.0.0.1:5001/recipes -H "Content-Type: application/json" \
     -d '{"title": "Toast", "ingredients": "bread"}'
curl -X DELETE http://127.0.0.1:5001/recipes/1
```

## Endpoints

| Method | Path | Success | Errors |
|---|---|---|---|
| GET | /recipes | 200 | |
| GET | /recipes/&lt;id&gt; | 200 | 404 |
| POST | /recipes | 201 | 400 bad body · 409 duplicate title |
| PATCH | /recipes/&lt;id&gt; | 200 | 400 · 404 · 409 |
| DELETE | /recipes/&lt;id&gt; | 204 | 404 |

`is_public` is stored on every recipe but nothing enforces it yet - by the end
of Unit 3, private recipes will only be visible to their owners.

start up
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 init_db.py
python3 app.py
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py

git remote set-url origin <https://github.com/theoneandonlykiarrica/recipe-box-api.git>
git remote -v# recipe-box-api
git add README.md
git commit -m "Update README notes"
git push
python3 app.py
git status
git add .
git commit -m "Add and verify user registration and login with hashed passwords"
git push

call api 

curl -i -X POST http://127.0.0.1:5001/register \
  -H "Content-Type: application/json" \
  -d '{"email": "kiarrica2018@gmail.com", "username": "Kiarrica24", "password": "password123"}'

curl -i -X POST http://127.0.0.1:5001/login \
  -H "Content-Type: application/json" \
  -d '{"username": "Kiarrica24", "password": "password123"}'

sqlite3 recipes.db
.tables
PRAGMA table_info(users);
SELECT id, username, email, password_hash FROM users;
.exit

/Library/Frameworks/Python.framework/Versions/3.11/bin/python3 app.py


# No token – should be 401
curl -i -X POST http://127.0.0.1:5001/recipes \
  -H "Content-Type: application/json" \
  -d '{"title":"T1","ingredients":"I1"}'

  # 1) PATCH without token → 401
curl -i -X PATCH http://127.0.0.1:5001/recipes/3 \
  -H "Content-Type: application/json" \
  -d '{"title":"Updated"}'

# 2) DELETE without token → 401
curl -i -X DELETE http://127.0.0.1:5001/recipes/3

# 3) PATCH with token → should hit your normal logic
curl -i -X PATCH http://127.0.0.1:5001/recipes/3 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI1IiwiZXhwIjoxNzk3NzM4MjcwfQ.-s3VN5hSbT8RVCphm3bVJ_RynwHzugUnSGsQerUsUUU" \
  -d '{"title":"Marry Me Chicken"}'



  python -m pip install dotenv

  TOKEN_A="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0IiwiZXhwIjoxNzk3NzQ0MzA0fQ.nykmCyIgWPqCB8cBfvhEP7YxrE_yVxiT67ktCqTJgUk"

TOKEN_B="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI1IiwiZXhwIjoxNzk3NzQ0MzU3fQ.dPAc7AKNtrXCnyUHIYgcbwMOp6B32YhoI6RA7VlUgxQ"

curl -i -X POST http://127.0.0.1:5001/recipes \
-H "Content-Type: application/json" \
-H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0IiwiZXhwIjoxNzk3ODIyOTQ2LCJyb2xlIjoidXNlciJ9.YAdd_Q85eLC43CxA85vMDubLa8u0pAUz9fQWU5VUInA" \
-d '{
  "title": "Test 2Recipe",
  "ingredients": "Rice, chicken",
  "instructions": "Cook thoroughly",
  "is_public": true
}'


curl -i -X DELETE http://127.0.0.1:5001/recipes/4 \
-H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI1IiwiZXhwIjoxNzk3NzQ0MzU3fQ.dPAc7AKNtrXCnyUHIYgcbwMOp6B32YhoI6RA7VlUgxQ"

curl -i -X DELETE http://127.0.0.1:5001/recipes/4 \
-H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0IiwiZXhwIjoxNzk3NzQ0MzA0fQ.nykmCyIgWPqCB8cBfvhEP7YxrE_yVxiT67ktCqTJgUk"

SELECT * FROM recipes WHERE id = 5;

curl -i -X PATCH \
  http://127.0.0.1:5001/recipes/4 \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI1IiwiZXhwIjoxNzk3NzQ5MTA0fQ.EXAPCFLCZx1SRa_aAlPAUWk1vveMkQr7Uz19tS7a-zY" \
  -H "Content-Type: application/json" \
  -d '{"title":"Updated Recipe"}'

  curl -i -X PATCH http://127.0.0.1:5001/recipes/ \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI1IiwiZXhwIjoxNzk3NzQ5MTA0fQ.EXAPCFLCZx1SRa_aAlPAUWk1vveMkQr7Uz19tS7a-zY" \
  -H "Content-Type: application/json" \
  -d '{"title": "Owner Updated Recipe"}'




  eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI1IiwiZXhwIjoxNzk3ODA3MjIwLCJyb2xlIjoidXNlciJ9.FRuJQiYVJM9ZGqL8jobzkCSdMIa6q_Y7qjzFzKeQnzQ

  curl -i -X PATCH http://localhost:5001/recipes/6 \
  -H "Authorization: Bearer
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI1IiwiZXhwIjoxNzk3ODI1MDMzLCJyb2xlIjoiYWRtaW4ifQ.NYaL1Lr5myuIIFmRQT_2zaIu5Uv1wYOIyH-z2Kp5Vp4" \
  -H "Content-Type: application/json" \
  -d '{"title": "Update admin not mine"}'

  curl -i -X DELETE http://localhost:5001/recipes/5 \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI1IiwiZXhwIjoxNzk3ODI1MDMzLCJyb2xlIjoiYWRtaW4ifQ.NYaL1Lr5myuIIFmRQT_2zaIu5Uv1wYOIyH-z2Kp5Vp4"\
  -H "Content-Type: application/json" \
  -d '{"title": "Should admin be allowed"}'


cd recipe-box-api
git status
git add .
git commit -m "Secure recipe API with auth, ownership, and admin checks"
git push
