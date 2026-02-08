from environs import Env

env = Env()
env.read_env(path='.env')

BOT_TOKEN = '7256660088:AAHd6JtlitjbiO5Rq2cXkNd8ZVA6BuygXbg'
DEVELOPER_ID = 6694540375
DB_NAME='course_bot_db'
DB_USER='course_bot_user'
DB_PASS='course_bot_pass'
DB_HOST='localhost' 

DB_PORT='5432'

DB_CONFIG = {
    "database": DB_NAME,
    "user": DB_USER,
    "port": DB_PORT,
    "host": DB_HOST,
    "password": DB_PASS
}
