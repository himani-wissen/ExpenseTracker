"""Create all SQLAlchemy tables for the app (development convenience)."""
import sys
from pathlib import Path
repo_root = str(Path(__file__).resolve().parents[1])
sys.path.insert(0, repo_root)

from app.db.database import engine
from app.db.base import Base
# Ensure models are imported so they register with Base.metadata
import app.models.user
import app.models.category
import app.models.transaction
import app.models.budget

print('Creating tables...')
Base.metadata.create_all(bind=engine)
print('Done')
