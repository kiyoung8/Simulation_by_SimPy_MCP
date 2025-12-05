"""
Simulation Schema Definitions

Provides structured schema definitions for simulation systems
that can be consumed by LLMs through MCP.

Available Schemas:
- MM1_SCHEMA: Single-server M/M/1 queuing system
- MMC_SCHEMA: Multi-server M/M/c queuing system
- MPS_SCHEMA: Matrix Production System (manufacturing)
"""

from .mm1_schema import MM1_SCHEMA
from .mmc_schema import MMC_SCHEMA
from .mps_schema import MPS_SCHEMA

__all__ = ["MM1_SCHEMA", "MMC_SCHEMA", "MPS_SCHEMA"]
