import pg8000


def get_connection():
    return pg8000.connect(
        database="fotostudio_db",
        user="postgres",
        password="поменять_пароль",
        host="localhost",
        port=5432,
    )
