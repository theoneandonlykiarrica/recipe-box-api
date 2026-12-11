# Security baseline – anonymous access

2026-12-04

- Anonymous GET http://127.0.0.1:5000/recipes → 200 OK, returns public and non-public recipes.
- Anonymous PATCH http://127.0.0.1:5000/recipes/3 → 200 OK, updates private recipe title.
- Anonymous DELETE http://127.0.0.1:5000/recipes/3 → 204 No Content, deletes private recipe.

 