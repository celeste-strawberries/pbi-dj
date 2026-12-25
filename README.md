# UK Road Safety (Django)

## Essayer avec des données fictives
    pip install "Django>=5.0,<6"
    python demo.py
    python manage.py runserver
Ouvrir http://127.0.0.1:8000

## Brancher votre entrepôt SQL Server (PowerShell)
    pip install -r requirements.txt
    $env:DB_ENGINE="mssql"; $env:DB_HOST="localhost"
    python manage.py runserver
Authentification Windows par défaut ; sinon définir DB_USER et DB_PASSWORD.
ODBC Driver 17 for SQL Server est requis.

## Pas encore repris de Power BI
Cartes, résultats ML (K-modes, DBSCAN, SARIMA, Apriori), score de risque,
déprivation, classement par autorité locale, filtres autres que l'année.
