"""
Simulation Domains

Contains domain-specific simulation implementations:
- queuing: M/M/1, M/M/c queuing systems
- manufacturing: MPS (Matrix Production System)
"""

from . import queuing

__all__ = ["queuing"]
