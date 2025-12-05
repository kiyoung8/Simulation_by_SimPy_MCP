"""
Queuing Systems Domain

Contains M/M/1 and M/M/c queuing system implementations.
"""

# Re-export schemas
from ...schemas import MM1_SCHEMA, MMC_SCHEMA

# Re-export simulation classes (these remain in their original locations for now)
# Future: migrate to domains/queuing/mm1/simulation.py etc.

__all__ = [
    "MM1_SCHEMA",
    "MMC_SCHEMA"
]
