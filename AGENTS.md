# SecureTask

- Keep the Flask application in `app.py` and the CI/CD pipeline in one workflow.
- Use parameterized SQL, Jinja autoescaping and CSRF-protected POST routes for task changes.
- Run `pytest -v` and `bandit --severity-level high app.py` before changing the pipeline or application.
- Keep the demo accessible through localhost. Publish only scanned commit-tagged images from trusted runs on main.
