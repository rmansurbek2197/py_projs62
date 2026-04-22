import psycopg2
from psycopg2 import pool

class ConnectionPool:
    def __init__(self, minconn, maxconn, host, database, user, password):
        self.minconn = minconn
        self.maxconn = maxconn
        self.host = host
        self.database = database
        self.user = user
        self.password = password
        self.pool = self.create_pool()

    def create_pool(self):
        return pool.ThreadedConnectionPool(self.minconn, self.maxconn, 
                                            host=self.host, 
                                            database=self.database, 
                                            user=self.user, 
                                            password=self.password)

    def get_connection(self):
        return self.pool.getconn()

    def return_connection(self, conn):
        self.pool.putconn(conn)

    def close_all_connections(self):
        self.pool.closeall()

class DatabaseConnection:
    def __init__(self, connection_pool):
        self.connection_pool = connection_pool
        self.connection = None

    def __enter__(self):
        self.connection = self.connection_pool.get_connection()
        return self.connection

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.connection_pool.return_connection(self.connection)

connection_pool = ConnectionPool(1, 10, 'localhost', 'mydatabase', 'myuser', 'mypassword')

with DatabaseConnection(connection_pool) as conn:
    with conn.cursor() as cur:
        cur.execute('SELECT * FROM mytable')
        rows = cur.fetchall()
        for row in rows:
            print(row)

connection_pool.close_all_connections()

connection_pool2 = ConnectionPool(1, 10, 'localhost', 'mydatabase', 'myuser', 'mypassword')

with DatabaseConnection(connection_pool2) as conn2:
    with conn2.cursor() as cur2:
        cur2.execute('SELECT * FROM mytable2')
        rows = cur2.fetchall()
        for row in rows:
            print(row)

connection_pool2.close_all_connections()