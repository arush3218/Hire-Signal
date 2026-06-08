import logging
from backend.database import engine, Base
# Import models to register them on Base.metadata
import backend.models  # noqa

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init():
    logger.info("Creating all database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Done.")

if __name__ == "__main__":
    init()
