# Pipeline de données Fantasy Premier League

Pipeline de données en Python qui récupère les données de l'API Fantasy Premier League (FPL), les transforme, les valide, puis les stocke dans PostgreSQL. Il conserve l'historique des joueurs et des équipes, qui servira plus tard à entraîner un modèle prédisant les points des joueurs au prochain Gameweek.

## Architecture

```text
API FPL
   |
   v
Extraction (requests)
   |
   v
Couche RAW : fichiers JSON dans data/raw/
   |
   v
Transformation et validation (Pandas)
   |
   v
Chargement (SQLAlchemy)
   |
   v
PostgreSQL (Docker)
```

Deux sources sont utilisées :

- `bootstrap-static` : joueurs, équipes et calendrier des Gameweeks. Chaque extraction est enregistrée dans un nouveau fichier horodaté en UTC.
- `event/{gw}/live` : statistiques des joueurs pour un Gameweek. Seuls les Gameweeks terminés et absents de `data/raw/` sont téléchargés.

Si une validation échoue, le script s'arrête avec une erreur et les données concernées ne sont pas chargées.

## Technologies

- Python, Requests, Pandas
- SQLAlchemy et psycopg2
- PostgreSQL dans Docker
- python-dotenv pour la configuration

## Modèle de données

| Table | Une ligne représente | Chargement |
|---|---|---|
| `teams` | une équipe | mise à jour |
| `players` | un joueur | mise à jour |
| `gameweeks` | un Gameweek | mise à jour |
| `team_snapshots` | une équipe, à un instant donné, avant un Gameweek | historique |
| `player_snapshots` | un joueur, à un instant donné, avant un Gameweek | historique |
| `player_gameweek_stats` | les performances d'un joueur sur un Gameweek | historique |

- **Mise à jour** : `ON CONFLICT DO UPDATE`. La table contient toujours le dernier état connu.
- **Historique** : `ON CONFLICT DO NOTHING`. Une observation enregistrée n'est jamais modifiée.

Les scripts peuvent donc être relancés sans créer de doublons. Sept clés étrangères relient les tables. Le schéma complet se trouve dans [`sql/schema.sql`](sql/schema.sql).

## Installation

Prérequis : Python, Docker et Git. Les commandes sont écrites pour Windows.

**1. Récupérer le projet et installer les dépendances**

```powershell
git clone https://github.com/alibenhassine/fpl-data-pipeline.git
cd fpl-data-pipeline
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
```

**2. Configurer le mot de passe**

Créer un fichier `.env` à la racine du projet :

```text
DB_PASSWORD=votre_mot_de_passe
```

**3. Démarrer PostgreSQL et créer les tables**

Utiliser le même mot de passe que dans `.env` :

```powershell
docker run --name postgres-foot -e POSTGRES_PASSWORD=votre_mot_de_passe -p 5432:5432 -d postgres:18
docker exec postgres-foot createdb -U postgres fpl_data_base
docker cp sql/schema.sql postgres-foot:/tmp/schema.sql
docker exec postgres-foot psql -U postgres -d fpl_data_base -f /tmp/schema.sql
```

## Utilisation

Extraire les données :

```powershell
python src/sourcing.py
```

Puis les charger, dans cet ordre, car les clés étrangères exigent que les tables de référence soient remplies en premier :

```powershell
python src/load_teams.py
python src/load_players.py
python src/load_gameweeks.py
python src/load_team_snapshots.py
python src/load_player_snapshots.py
python src/load_player_gameweek_stats.py
```
## Tests

```powershell
python -m pip install -r requirements.txt
python -m pytest
```

## Organisation du code

```text
src/
├── sourcing.py          extraction depuis l'API et sauvegarde en JSON
├── transform_*.py       transformation et validation, un module par table
├── load_*.py            chargement dans PostgreSQL, un module par table
├── database.py          connexion à PostgreSQL
├── project_paths.py     chemins du projet
└── bootstrap_utils.py   fonctions communes aux snapshots
sql/
└── schema.sql           structure de la base
```

## État du projet

**Fait**

- Extraction des données et sauvegarde des fichiers JSON
- Transformation et validation des six tables
- Chargement dans PostgreSQL, avec clés primaires et étrangères
- Historisation des joueurs et des équipes
- Tests unitaires avec pytest (extraction, transformations, validations)


**À venir**

- Orchestration avec Airflow
- Transformations SQL avec dbt
- Feature engineering et modèle de prédiction
