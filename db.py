from sqlmodel import SQLModel, create_engine, Session

URL = "mysql+pymysql://root@localhost:3306/project_db"

engine = create_engine(URL, echo=True)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


create_db_and_tables()