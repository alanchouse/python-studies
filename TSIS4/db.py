import psycopg2
from config import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD


def connect_db():
   
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )


def prepare_database():
   
    connection = connect_db()
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id SERIAL PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS game_sessions (
            id SERIAL PRIMARY KEY,
            player_id INTEGER REFERENCES players(id),
            score INTEGER NOT NULL,
            level_reached INTEGER NOT NULL,
            played_at TIMESTAMP DEFAULT NOW()
        )
    """)
    connection.commit()
    cursor.close()
    connection.close()


def get_player_id(username):
    connection = connect_db()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO players (username) VALUES (%s) ON CONFLICT (username) DO NOTHING",
        (username,)
    )
    cursor.execute("SELECT id FROM players WHERE username = %s", (username,))
    player_id = cursor.fetchone()[0]
    connection.commit()
    cursor.close()
    connection.close()
    return player_id


def save_result(username, score, level):
   
    player_id = get_player_id(username)
    connection = connect_db()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO game_sessions (player_id, score, level_reached) VALUES (%s, %s, %s)",
        (player_id, score, level)
    )
    connection.commit()
    cursor.close()
    connection.close()


def get_personal_best(username):
    connection = connect_db()
    cursor = connection.cursor()
    cursor.execute("""
        SELECT COALESCE(MAX(game_sessions.score), 0)
        FROM game_sessions
        JOIN players ON players.id = game_sessions.player_id
        WHERE players.username = %s
    """, (username,))
    best = cursor.fetchone()[0]
    cursor.close()
    connection.close()
    return best


def get_top_scores():
    connection = connect_db()
    cursor = connection.cursor()
    cursor.execute("""
        SELECT players.username, game_sessions.score,
               game_sessions.level_reached, game_sessions.played_at
        FROM game_sessions
        JOIN players ON players.id = game_sessions.player_id
        ORDER BY game_sessions.score DESC
        LIMIT 10
    """)
    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return rows
