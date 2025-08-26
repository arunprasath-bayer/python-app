from fastapi import FastAPI
from pydantic import BaseModel
from databases import Database
import sqlalchemy

# Database connection
DATABASE_URL = "postgresql://postgres:postgres@db:5432/postgres"
database = Database(DATABASE_URL)
metadata = sqlalchemy.MetaData()

# Define user table
user = sqlalchemy.Table(
    "user",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column("name", sqlalchemy.String),
    sqlalchemy.Column("age", sqlalchemy.Integer),
    sqlalchemy.Column("address", sqlalchemy.String),
    sqlalchemy.Column("role", sqlalchemy.String),
)

# Create the engine and tables
engine = sqlalchemy.create_engine(DATABASE_URL)
metadata.create_all(engine)

# FastAPI app
app = FastAPI()

# Pydantic model for user input
class UserInput(BaseModel):
    name: str
    age: int
    address: str
    role: str

@app.on_event("startup")
async def startup():
    await database.connect()

@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()

@app.post("/users/")
async def create_user(user_data: UserInput):
    # Insert user data into DB
    query = user.insert().values(
        name=user_data.name,
        age=user_data.age,
        address=user_data.address,
        role=user_data.role
    )
    await database.execute(query)
    return {"message": "User inserted successfully", "user": user_data}
