from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# Update these values to match your local PostgreSQL setup.
# Edit the placeholders below before running the loader or ETL scripts.
USERNAME = "YOUR_USERNAME"
PASSWORD = "YOUR_PASSWORD"
HOST = "localhost"
PORT = 5432
DATABASE = "YOUR_DATABASE"

url = URL.create(
    drivername="postgresql+psycopg",
    username=USERNAME,
    password=PASSWORD,
    host=HOST,
    port=PORT,
    database=DATABASE,
)

engine = create_engine(url)