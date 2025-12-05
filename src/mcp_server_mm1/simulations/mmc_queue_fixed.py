"""
M/M/c Queue Simulation with Error Handling Fixed
"""

import simpy
import random
import numpy as np
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
import math


@dataclass
class MMcConfig:
    """Configuration for M/M/c simulation"""
    arrival_rate: float
    service_rate: float
    num_servers: int = 1
    simulation_time: float = 10000.0
    random_seed: int = 42
    initial_queue_size: int = 0

    def validate(self) -> None:
        """Validate configuration parameters"""
        if self.arrival_rate <= 0:
            raise ValueError(f"arrival_rate must be positive")
        if self.service_rate <= 0:
            raise ValueError(f"service_rate must be positive")
        if self.num_servers < 1:
            raise ValueError(f"num_servers must be >= 1")
        if self.initial_queue_size < 0:
            raise ValueError(f"initial_queue_size must be >= 0")
        if self.simulation_time <= 0:
            raise ValueError(f"simulation_time must be positive")

        # Check stability
        rho = self.arrival_rate / (self.num_servers * self.service_rate)
        if rho >= 1:
            raise ValueError(
                f"System unstable: ρ = {rho:.4f} >= 1. "
                f"Need λ < c*μ: {self.arrival_rate} < {self.num_servers}*{self.service_rate}"
            )


class MMcQueueSimulation:
    """M/M/c queue simulation with robust error handling"""

    def __init__(self, config: MMcConfig):
        self.config = config
        config.validate()

        # Metrics collection
        self.waiting_times = []
        self.system_times = []
        self.queue_length_samples = []
        self.server_utilization_samples = []
        self.initial_customers_served = 0
        self.new_customers_served = 0

    def safe_mean(self, values: List[float], default: float = 0.0) -> float:
        """Calculate mean with empty list handling"""
        if not values:
            return default
        return float(np.mean(values))

    def safe_max(self, values: List[float], default: float = 0.0) -> float:
        """Calculate max with empty list handling"""
        if not values:
            return default
        return float(np.max(values))

    def safe_min(self, values: List[float], default: float = 0.0) -> float:
        """Calculate min with empty list handling"""
        if not values:
            return default
        return float(np.min(values))

    def run(self) -> Dict[str, Any]:
        """Execute simulation and return metrics"""
        try:
            # Set random seed
            random.seed(self.config.random_seed)
            np.random.seed(self.config.random_seed)

            # Create SimPy environment
            env = simpy.Environment()

            # Create multi-server resource
            server = simpy.Resource(env, capacity=self.config.num_servers)

            # Add initial customers to queue
            if self.config.initial_queue_size > 0:
                for i in range(self.config.initial_queue_size):
                    env.process(self.customer_process(env, server, f"initial_{i}",
                                                     arrival_time=0.0,
                                                     is_initial=True))

            # Start new customer generator
            env.process(self.customer_generator(env, server))

            # Start metric collection
            env.process(self.collect_metrics(env, server))

            # Run simulation
            env.run(until=self.config.simulation_time)

            # Calculate and return metrics
            return self.calculate_metrics()

        except Exception as e:
            # Return error metrics instead of crashing
            return {
                "error": str(e),
                "model_type": f"M/M/{self.config.num_servers}",
                "initial_queue_size": self.config.initial_queue_size,
                "customers_served_total": len(self.system_times),
                "simulation_completed": False
            }

    def customer_generator(self, env, server):
        """Generate new customers with Poisson arrivals"""
        customer_id = 0
        while True:
            try:
                # Exponential inter-arrival time
                inter_arrival = random.expovariate(self.config.arrival_rate)
                yield env.timeout(inter_arrival)

                customer_id += 1
                env.process(self.customer_process(env, server, f"new_{customer_id}",
                                                 arrival_time=env.now,
                                                 is_initial=False))
            except Exception as e:
                print(f"Error in customer generator: {e}")
                continue

    def customer_process(self, env, server, customer_id, arrival_time, is_initial=False):
        """Customer service process"""
        try:
            # Request server
            with server.request() as request:
                yield request

                # Record waiting time
                wait_time = env.now - arrival_time
                self.waiting_times.append(wait_time)

                # Exponential service time
                service_time = random.expovariate(self.config.service_rate)
                yield env.timeout(service_time)

                # Record system time
                system_time = env.now - arrival_time
                self.system_times.append(system_time)

                # Track customer type
                if is_initial:
                    self.initial_customers_served += 1
                else:
                    self.new_customers_served += 1

        except Exception as e:
            print(f"Error processing customer {customer_id}: {e}")

    def collect_metrics(self, env, server):
        """Periodically sample queue length and utilization"""
        # Small initial delay
        yield env.timeout(0.01)

        while True:
            try:
                yield env.timeout(1.0)

                # Queue length (waiting customers)
                queue_length = len(server.queue)
                self.queue_length_samples.append(queue_length)

                # Server utilization
                busy_servers = server.count
                utilization = busy_servers / self.config.num_servers
                self.server_utilization_samples.append(utilization)

            except Exception as e:
                print(f"Error collecting metrics: {e}")
                continue

    def calculate_metrics(self) -> Dict[str, Any]:
        """Calculate performance metrics with error handling"""
        try:
            # Handle initial customers metrics
            initial_metrics = {}
            if self.config.initial_queue_size > 0 and self.initial_customers_served > 0:
                # Safely slice arrays
                actual_initial_served = min(self.initial_customers_served, len(self.waiting_times))

                if actual_initial_served > 0:
                    initial_wait_times = self.waiting_times[:actual_initial_served]
                    initial_system_times = self.system_times[:actual_initial_served]

                    initial_metrics = {
                        "initial_customers_served": actual_initial_served,
                        "initial_avg_wait": self.safe_mean(initial_wait_times),
                        "initial_max_wait": self.safe_max(initial_wait_times),
                        "time_to_clear_initial": self.safe_max(initial_system_times)
                    }

            # Calculate percentage with safe division
            pct_immediate = 0.0
            if self.waiting_times:
                immediate_count = sum(1 for w in self.waiting_times if w < 0.01)
                pct_immediate = (immediate_count / len(self.waiting_times)) * 100

            return {
                "model_type": f"M/M/{self.config.num_servers}",
                "initial_queue_size": self.config.initial_queue_size,
                "utilization": self.safe_mean(self.server_utilization_samples),
                "avg_queue_length": self.safe_mean(self.queue_length_samples),
                "avg_waiting_time": self.safe_mean(self.waiting_times),
                "avg_system_time": self.safe_mean(self.system_times),
                "max_waiting_time": self.safe_max(self.waiting_times),
                "min_waiting_time": self.safe_min(self.waiting_times),
                "customers_served_total": len(self.system_times),
                "new_customers_served": self.new_customers_served,
                "max_queue_length": self.safe_max(self.queue_length_samples),
                "pct_immediate_service": pct_immediate,
                "simulation_completed": True,
                **initial_metrics
            }

        except Exception as e:
            return {
                "error": f"Error in calculate_metrics: {str(e)}",
                "model_type": f"M/M/{self.config.num_servers}",
                "customers_served_total": len(self.system_times),
                "simulation_completed": False
            }


def calculate_mmc_theoretical(arrival_rate: float, service_rate: float, num_servers: int) -> Dict[str, Any]:
    """Calculate M/M/c theoretical metrics with error handling"""
    try:
        λ = arrival_rate
        μ = service_rate
        c = num_servers
        ρ = λ / (c * μ)

        if ρ >= 1:
            return {"error": f"System unstable: ρ={ρ:.3f} >= 1"}

        # Calculate P0 (probability of empty system)
        sum_term = sum([(λ/μ)**n / math.factorial(n) for n in range(c)])
        last_term = (λ/μ)**c / (math.factorial(c) * (1 - ρ))
        P0 = 1 / (sum_term + last_term)

        # Erlang C formula
        Pc = ((λ/μ)**c / math.factorial(c)) * P0 / (1 - ρ)

        # Performance metrics
        Lq = Pc * ρ / (1 - ρ)  # Average queue length
        Wq = Lq / λ  # Average waiting time
        W = Wq + 1/μ  # Average system time
        L = λ * W  # Average number in system

        return {
            "model_type": f"M/M/{c}",
            "utilization": ρ,
            "P0": P0,
            "Pc_erlang": Pc,
            "avg_queue_length": Lq,
            "avg_waiting_time": Wq,
            "avg_system_time": W,
            "avg_num_in_system": L
        }

    except Exception as e:
        return {
            "error": f"Error in theoretical calculation: {str(e)}",
            "model_type": f"M/M/{num_servers}"
        }


def test_with_various_scenarios():
    """Test with different scenarios to check error handling"""

    test_cases = [
        # Normal case
        {"arrival_rate": 12, "service_rate": 5, "num_servers": 3, "initial_queue_size": 0},
        # With initial queue
        {"arrival_rate": 12, "service_rate": 5, "num_servers": 3, "initial_queue_size": 100},
        # Very short simulation
        {"arrival_rate": 1, "service_rate": 2, "num_servers": 1, "initial_queue_size": 0, "simulation_time": 10},
        # High utilization
        {"arrival_rate": 14, "service_rate": 5, "num_servers": 3, "initial_queue_size": 50},
    ]

    for i, params in enumerate(test_cases):
        print(f"\n=== Test Case {i+1} ===")
        print(f"Parameters: {params}")

        config = MMcConfig(**params)
        sim = MMcQueueSimulation(config)
        results = sim.run()

        if "error" in results:
            print(f"Error occurred: {results['error']}")
        else:
            print(f"Utilization: {results['utilization']:.3f}")
            print(f"Avg Waiting Time: {results['avg_waiting_time']:.3f}")
            print(f"Customers Served: {results['customers_served_total']}")
            print(f"Simulation Completed: {results['simulation_completed']}")


if __name__ == "__main__":
    print("Testing M/M/c simulation with error handling...")
    test_with_various_scenarios()