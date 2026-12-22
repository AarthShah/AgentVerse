from typing import Callable, Dict, List, Optional, Any

TECH_STACK: Dict[str, List[str]] = {
    "web": ["flask", "fastapi", "django", "sqlalchemy", "gunicorn"],
    "ml": ["scikit-learn", "tensorflow", "pytorch", "pandas", "numpy"],
    "data": ["pandas", "numpy", "sqlalchemy", "alembic", "dask"],
    "testing": ["pytest", "tox", "coverage", "hypothesis"],
}
