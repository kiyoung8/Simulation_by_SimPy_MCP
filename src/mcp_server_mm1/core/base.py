"""
Base Classes for Simulation Systems

Abstract base classes that define the interface for all simulation types
(queuing systems, manufacturing systems, etc.)
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass
class SimulationConfig(ABC):
    """
    Base configuration for all simulation types.

    All simulation configurations must inherit from this class
    and define their specific parameters.
    """
    simulation_time: float
    random_seed: Optional[int] = None

    @abstractmethod
    def validate(self) -> Dict[str, Any]:
        """
        Validate the configuration.

        Returns:
            Dict with 'valid' boolean and any validation messages
        """
        pass

    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary."""
        return {
            "simulation_time": self.simulation_time,
            "random_seed": self.random_seed
        }


@dataclass
class SimulationResult(ABC):
    """
    Base result class for all simulation types.

    All simulation results must inherit from this class
    and implement the required methods.
    """

    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Convert results to dictionary for JSON serialization."""
        pass

    @abstractmethod
    def get_summary(self) -> str:
        """Get a human-readable summary of results."""
        pass


class SimulationSchema(ABC):
    """
    Base schema interface for providing LLM context.

    Schemas provide structured information about simulation systems
    that can be consumed by LLMs through MCP resources.
    """

    @abstractmethod
    def get_full_schema(self) -> Dict[str, Any]:
        """Get the complete schema as a dictionary."""
        pass

    @abstractmethod
    def get_parameters(self) -> Dict[str, Any]:
        """Get parameter definitions."""
        pass

    @abstractmethod
    def get_metrics(self) -> Dict[str, Any]:
        """Get performance metric definitions."""
        pass

    @abstractmethod
    def get_formulas(self) -> Dict[str, Any]:
        """Get theoretical formulas."""
        pass

    def get_examples(self) -> list:
        """Get example configurations."""
        return []

    def get_literature(self) -> list:
        """Get literature references."""
        return []


class SimulationRunner(ABC):
    """
    Base runner interface for executing simulations.

    All simulation runners must implement run() method.
    """

    def __init__(self, config: SimulationConfig):
        """
        Initialize runner with configuration.

        Args:
            config: Simulation configuration
        """
        self.config = config
        self._validate_config()

    def _validate_config(self):
        """Validate configuration on initialization."""
        validation = self.config.validate()
        if not validation.get("valid", False):
            raise ValueError(f"Invalid configuration: {validation}")

    @abstractmethod
    def run(self) -> SimulationResult:
        """
        Execute the simulation.

        Returns:
            SimulationResult with performance metrics
        """
        pass

    @abstractmethod
    def get_theoretical_results(self) -> Dict[str, Any]:
        """
        Calculate theoretical expected results.

        Returns:
            Dictionary with theoretical performance metrics
        """
        pass

    def compare_with_theory(self) -> Dict[str, Any]:
        """
        Run simulation and compare with theoretical values.

        Returns:
            Dictionary containing simulation results, theoretical values,
            and comparison metrics (errors, MAPE, etc.)
        """
        sim_results = self.run()
        theo_results = self.get_theoretical_results()

        return {
            "simulation": sim_results.to_dict(),
            "theoretical": theo_results,
            "comparison": self._calculate_errors(sim_results, theo_results)
        }

    def _calculate_errors(
        self,
        sim_results: SimulationResult,
        theo_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate error metrics between simulation and theory.

        Override in subclasses for specific error calculations.
        """
        return {"note": "Override _calculate_errors in subclass"}
