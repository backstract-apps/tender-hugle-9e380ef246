

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-030f87c912394137975e4c19a9dbce44-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEzNTM2NTQsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjMGYzLWE0MDEtNzVkZC1hYWIyLThjMDgzZGE5NjFhNCJdfSwicnciOnsibnMiOlsiMDE5ZWMwZjMtYTQwMS03NWRkLWFhYjItOGMwODNkYTk2MWE0Il19fSwicmlkIjoiYzkzMWQyNzQtNzAyNy00NDM5LWJhZjEtODVhNDZjOTU2NTVlIn0.pLuKMpcRD539-dvbC0xD9QSWecPsWOnyuFoo4TQ3A-quTb_RqycICV8yKM0Pe3zt6NwDWjQ-LRY-VN6-NXPoDQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

