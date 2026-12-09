# SecureTask

SecureTask est un projet pédagogique qui suit une application de gestion de tâches depuis le code jusqu’au déploiement. Le tableau de bord permet d’ajouter, de terminer et de supprimer des tâches, avec des compteurs pour suivre leur état.

## Architecture et outils

Le navigateur envoie ses requêtes HTTP à Flask. `app.py` valide les saisies, utilise des requêtes SQL paramétrées et lit ou écrit les tâches dans SQLite. Flask génère le HTML avec Jinja, qui échappe automatiquement les titres saisis. Les formulaires de modification utilisent POST et un jeton CSRF. `GET /health` exécute une requête sur la table des tâches et renvoie 200 si elle est accessible, ou 503 en cas d’erreur SQLite.

La pile comprend Python 3.12, Flask, Flask-WTF, SQLite, Jinja, CSS, Gunicorn, Docker Compose, Pytest, Bandit, Trivy et GitHub Actions.

## Installation locale

```sh
python -m venv .venv
# Linux ou macOS
source .venv/bin/activate
# Windows PowerShell, à la place de la ligne précédente
# .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
pytest -v
bandit --severity-level high app.py
flask --app app run
```

Ouvrir http://localhost:5000. La base locale est créée dans `instance/`. En l’absence de variable `SECRET_KEY`, Flask utilise une clé aléatoire générée au démarrage. Un redémarrage invalide les sessions et jetons CSRF en cours. L’application est sans authentification et destinée à une démonstration sur la boucle locale.

## Docker

```sh
docker compose up -d --build
curl http://localhost:5000/health
docker compose logs securetask
docker compose down
```

Ouvrir http://localhost:5000 pour utiliser le tableau de bord. Gunicorn s’exécute avec un utilisateur non privilégié et le volume nommé `tasks` conserve la base SQLite après l’arrêt du conteneur.

## Configuration de GitHub Actions

1. Créer un dépôt GitHub avec `main` comme branche par défaut et y ajouter les fichiers du projet. Activer GitHub Actions si nécessaire.
2. Lancer le workflow par un push sur `main`, une pull request vers `main` ou **Actions → SecureTask DevSecOps → Run workflow**.
3. Ouvrir le job dans l’onglet **Actions** pour consulter les résultats. L’image est construite, scannée et exécutée sur le même runner. Le workflow fonctionne sans secrets de dépôt.

## Étapes du pipeline

| Étape | Exécution |
| --- | --- |
| Préparation | GitHub Actions récupère le code, configure Python et installe les dépendances. |
| Tests | Pytest vérifie les parcours principaux avec une base temporaire. |
| SAST | Bandit analyse `app.py` et bloque les résultats de sévérité élevée. |
| Construction | Docker construit l’image et utilise le SHA du commit comme tag. |
| Analyse de l’image | Trivy affiche les vulnérabilités détectées. Un second passage bloque les vulnérabilités HIGH ou CRITICAL pour lesquelles un correctif existe. |
| Exécution et vérification | Le runner démarre l’image locale scannée et tente au maximum 15 requêtes vers `/health`. En cas d’échec, il affiche les journaux. Le conteneur est supprimé en fin d’étape. |

```mermaid
flowchart TD
    A[Préparation] --> B[Pytest] --> C[Bandit] --> D[Build Docker] --> E[Trivy]
    E -->|Succès| G[Exécution temporaire et contrôle de santé]
    B -->|Échec| X[Arrêt]
    C -->|Échec| X
    E -->|Échec| X
```

## DevOps et DevSecOps

Le DevOps rapproche le développement et l’exploitation en automatisant les tests, la construction et le déploiement. Le DevSecOps intègre des contrôles de sécurité à ces étapes. Le SAST inspecte le code source sans exécuter l’application. Le scan d’image compare les versions des composants présents dans le conteneur à une base de vulnérabilités connues. Un contrôle obligatoire en échec bloque les étapes suivantes.

## Scénarios de démonstration

1. **Pipeline réussi.** Lancer le workflow sur `main`. Montrer les tests et les scans réussis, le tag du commit dans le journal du build et la réponse `{"status":"ok"}` dans l’étape de vérification.
2. **Pipeline bloqué.** Créer une branche temporaire avec `git switch -c demo/bandit`. Dans `app.py`, ajouter une fonction inutilisée contenant `hashlib.md5(b"demo")` avec l’import `hashlib`. Lancer les tests et Bandit pour constater le signalement B324. Pour montrer l’arrêt dans Actions, ouvrir une pull request de démonstration vers `main` et la laisser ouverte sans fusionner. Bandit échoue avant la construction de l’image. Retirer la fonction et son import, puis vérifier qu’un nouveau passage du pipeline franchit Bandit. Fermer la pull request et supprimer la branche de démonstration.
