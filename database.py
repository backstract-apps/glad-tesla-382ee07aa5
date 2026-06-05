

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-ee94ed6bb6bb45848b740ea80f6c40b6-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA2NzAzMzksInAiOnsicm9hIjp7Im5zIjpbIjAxOWU5ODM5LTBlMDEtNzMyNS1hZGM3LTdjZWUyYTA2MzU3YyJdfSwicnciOnsibnMiOlsiMDE5ZTk4MzktMGUwMS03MzI1LWFkYzctN2NlZTJhMDYzNTdjIl19fSwicmlkIjoiZGUwYjIxOTYtMGE3NS00ZjhiLThkNmYtOWE5YzAzOGE2MDNjIn0.Gpct6h7q4jfTJSmsLGP3J63V_MmJGgqWhVfRyj5th2gSZ8qDAq-XIFTk71wjT6k_eo3hPh8P9I52SHCovF1MCA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

