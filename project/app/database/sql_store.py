"""SQLModel/SQLite storage adapter retained as the PZ #7 implementation stage."""
from pathlib import Path
from typing import Any
from sqlmodel import SQLModel, Session, create_engine, select
from app.models.sql_event import SQLEvent

class SQLiteEventStore:
    def __init__(self, database_url: str = 'sqlite:///./planner.db'):
        connect_args = {'check_same_thread': False} if database_url.startswith('sqlite') else {}
        self.engine = create_engine(database_url, connect_args=connect_args)
        SQLModel.metadata.create_all(self.engine)
    @staticmethod
    def serialize(row: SQLEvent) -> dict[str, Any]:
        return row.model_dump(mode='json')
    async def list(self):
        with Session(self.engine) as session:
            return [self.serialize(x) for x in session.exec(select(SQLEvent)).all()]
    async def get(self, event_id: str):
        try: key = int(event_id)
        except ValueError: return None
        with Session(self.engine) as session:
            row = session.get(SQLEvent, key)
            return self.serialize(row) if row else None
    async def create(self, data: dict):
        row = SQLEvent(**data)
        with Session(self.engine) as session:
            session.add(row); session.commit(); session.refresh(row)
            return self.serialize(row)
    async def update(self, event_id: str, data: dict):
        try: key = int(event_id)
        except ValueError: return None
        with Session(self.engine) as session:
            row = session.get(SQLEvent, key)
            if row is None: return None
            for k,v in data.items():
                if v is not None: setattr(row,k,v)
            session.add(row); session.commit(); session.refresh(row)
            return self.serialize(row)
    async def delete(self, event_id: str):
        try: key=int(event_id)
        except ValueError: return False
        with Session(self.engine) as session:
            row=session.get(SQLEvent,key)
            if row is None: return False
            session.delete(row);session.commit();return True
    async def close(self): self.engine.dispose()
