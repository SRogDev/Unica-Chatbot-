from backend.database import Base, engine
from backend.models.orm import DocumentoIndexado, FuenteWeb, LogConsulta

MODELS = (FuenteWeb, DocumentoIndexado, LogConsulta)


def create_tables() -> None:
    _ = MODELS
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    create_tables()
    print("Tablas creadas correctamente.")
