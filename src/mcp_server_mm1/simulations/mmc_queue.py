"""
M/M/c Queue Simulation using SimPy
Supports multiple servers (c >= 1)
"""

import simpy
import random
import numpy as np
from dataclasses import dataclass
from typing import List, Dict, Any
import math


@dataclass
class MMcConfig:
    """Configuration for M/M/c simulation"""
    arrival_rate: float
    service_rate: float
    num_servers: int = 1  # c servers
    simulation_time: float = 10000.0
    random_seed: int = 42

    def validate(self) -> None:
        """Validate configuration parameters"""
        if self.arrival_rate <= 0:
            raise ValueError(f"arrival_rate must be positive")
        if self.service_rate <= 0:
            raise ValueError(f"service_rate must be positive")
        if self.num_servers < 1:
            raise ValueError(f"num_servers must be >= 1")

        # Check stability: ρ = λ/(c*μ) < 1
        rho = self.arrival_rate / (self.num_servers * self.service_rate)
        if rho >= 1:
            raise ValueError(
                f"System unstable: ρ = {rho:.4f} >= 1. "
                f"Need λ < c*μ: {self.arrival_rate} < {self.num_servers}*{self.service_rate}"
            )


class MMcQueueSimulation:
    """M/M/c queue simulation with c servers"""

    def __init__(self, config: MMcConfig):
        self.config = config
        config.validate()

        # Metrics collection
        self.waiting_times = []
        self.system_times = []
        self.queue_length_samples = []
        self.server_utilization_samples = []

    def run(self) -> Dict[str, Any]:
        """Execute simulation and return metrics"""
        # Set random seed
        random.seed(self.config.random_seed)
        np.random.seed(self.config.random_seed)

        # Create SimPy environment
        env = simpy.Environment()

        # Create multi-server resource (c servers)
        server = simpy.Resource(env, capacity=self.config.num_servers)

        # Start customer generator
        env.process(self.customer_generator(env, server))

        # Start metric collection
        env.process(self.collect_metrics(env, server))

        # Run simulation
        env.run(until=self.config.simulation_time)

        # Calculate and return metrics
        return self.calculate_metrics()

    def customer_generator(self, env, server):
        """Generate customers with Poisson arrivals"""
        customer_id = 0
        while True:
            # Exponential inter-arrival time
            inter_arrival = random.expovariate(self.config.arrival_rate)
            yield env.timeout(inter_arrival)

            customer_id += 1
            env.process(self.customer_process(env, server, customer_id))

    def customer_process(self, env, server, customer_id):
        """Customer service process"""
        arrival_time = env.now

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

    def collect_metrics(self, env, server):
        """Periodically sample queue length and utilization"""
        while True:
            # Sample every 1 time unit
            yield env.timeout(1.0)

            # Queue length (waiting customers)
            queue_length = len(server.queue)
            self.queue_length_samples.append(queue_length)

            # Server utilization (busy servers / total servers)
            busy_servers = server.count
            utilization = busy_servers / self.config.num_servers
            self.server_utilization_samples.append(utilization)

    def calculate_metrics(self) -> Dict[str, Any]:
        """Calculate performance metrics"""
        return {
            "model_type": f"M/M/{self.config.num_servers}",
            "utilization": np.mean(self.server_utilization_samples),
            "avg_queue_length": np.mean(self.queue_length_samples),
            "avg_waiting_time": np.mean(self.waiting_times),
            "avg_system_time": np.mean(self.system_times),
            "customers_served": len(self.system_times),
            "max_queue_length": max(self.queue_length_samples),
            "pct_immediate_service": sum(1 for w in self.waiting_times if w < 0.01) / len(self.waiting_times) * 100
        }


def calculate_mmc_theoretical(arrival_rate: float, service_rate: float, num_servers: int) -> Dict[str, Any]:
    """Calculate M/M/c theoretical metrics using Erlang C formula"""
    λ = arrival_rate
    μ = service_rate
    c = num_servers
    ρ = λ / (c * μ)

    if ρ >= 1:
        return {"error": "System unstable"}

    # Calculate P0 (probability of empty system)
    sum_term = sum([(λ/μ)**n / math.factorial(n) for n in range(c)])
    last_term = (λ/μ)**c / (math.factorial(c) * (1 - ρ))
    P0 = 1 / (sum_term + last_term)

    # Erlang C formula (probability of queueing)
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


# Example usage
if __name__ == "__main__":
    # M/M/3 system
    config = MMcConfig(
        arrival_rate=12.0,
        service_rate=5.0,
        num_servers=3,
        simulation_time=10000.0
    )

    # Run simulation
    sim = MMcQueueSimulation(config)
    sim_results = sim.run()

    # Calculate theoretical
    theo_results = calculate_mmc_theoretical(12.0, 5.0, 3)

    print("=== M/M/3 Simulation Results ===")
    print(f"Utilization: {sim_results['utilization']:.3f}")
    print(f"Avg Waiting Time: {sim_results['avg_waiting_time']:.3f}")
    print(f"Avg Queue Length: {sim_results['avg_queue_length']:.3f}")

    print("\n=== M/M/3 Theoretical Results ===")
    print(f"Utilization: {theo_results['utilization']:.3f}")
    print(f"Avg Waiting Time: {theo_results['avg_waiting_time']:.3f}")
    print(f"Avg Queue Length: {theo_results['avg_queue_length']:.3f}")