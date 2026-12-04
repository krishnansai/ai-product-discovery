import os
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker
class Base(DeclarativeBase): pass
def build_engine(url):
    engine=create_engine(url,connect_args={'check_same_thread':False,'timeout':30} if url.startswith('sqlite') else {},pool_pre_ping=True)
    if url.startswith('sqlite'):
        @event.listens_for(engine,'connect')
        def fk(conn,record): conn.execute('PRAGMA foreign_keys=ON')
    return engine
engine=build_engine(os.getenv('DATABASE_URL','sqlite:///./discovery.db'))
Session=sessionmaker(engine,expire_on_commit=False)
