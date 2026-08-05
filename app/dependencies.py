# Re-export from the canonical location to avoid duplicate definitions.
# Kept for backwards compatibility; new code should import from app.db.dependencies.
from app.db.dependencies import get_db  # noqa: F401
