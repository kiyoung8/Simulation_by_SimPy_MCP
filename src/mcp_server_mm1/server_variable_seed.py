"""
Modified server with variable random seed support
"""

import time
import random
from typing import Dict, Any, Optional

@mcp.tool()
async def run_simulation(
    arrival_rate: float,
    service_rate: float,
    simulation_time: float = 10000.0,
    random_seed: Optional[int] = None  # None으로 변경!
) -> Dict[str, Any]:
    """
    Run M/M/1 queue simulation using SimPy

    Args:
        arrival_rate: λ (customers per time unit)
        service_rate: μ (customers per time unit)
        simulation_time: Duration of simulation
        random_seed: Random seed (None for random, int for fixed)
    """
    # 랜덤 시드 처리
    if random_seed is None:
        # 시간 기반 랜덤 시드 생성
        random_seed = int(time.time() * 1000) % 2147483647
        seed_type = "random"
    else:
        seed_type = "fixed"

    # 시뮬레이션 실행
    sim_metrics = run_mm1_simulation(
        arrival_rate=arrival_rate,
        service_rate=service_rate,
        simulation_time=simulation_time,
        random_seed=random_seed
    )

    return {
        "simulation_metrics": sim_metrics,
        "seed_info": {
            "type": seed_type,
            "value": random_seed
        }
    }

# 다양한 시드로 여러 번 실행하는 도구 추가
@mcp.tool()
async def run_multiple_simulations(
    arrival_rate: float,
    service_rate: float,
    simulation_time: float = 10000.0,
    num_replications: int = 5
) -> Dict[str, Any]:
    """
    Run multiple simulation replications with different seeds

    Returns statistics across all replications
    """
    results = []

    for i in range(num_replications):
        seed = int(time.time() * 1000 + i) % 2147483647

        sim_result = run_mm1_simulation(
            arrival_rate=arrival_rate,
            service_rate=service_rate,
            simulation_time=simulation_time,
            random_seed=seed
        )

        results.append({
            "replication": i + 1,
            "seed": seed,
            "metrics": sim_result
        })

    # 통계 계산
    import numpy as np

    wq_values = [r["metrics"]["avg_waiting_time"] for r in results]
    w_values = [r["metrics"]["avg_system_time"] for r in results]
    lq_values = [r["metrics"]["avg_queue_length"] for r in results]

    return {
        "replications": results,
        "statistics": {
            "avg_waiting_time": {
                "mean": np.mean(wq_values),
                "std": np.std(wq_values),
                "min": np.min(wq_values),
                "max": np.max(wq_values),
                "cv": np.std(wq_values) / np.mean(wq_values)  # 변동계수
            },
            "avg_system_time": {
                "mean": np.mean(w_values),
                "std": np.std(w_values),
                "min": np.min(w_values),
                "max": np.max(w_values),
                "cv": np.std(w_values) / np.mean(w_values)
            },
            "avg_queue_length": {
                "mean": np.mean(lq_values),
                "std": np.std(lq_values),
                "min": np.min(lq_values),
                "max": np.max(lq_values),
                "cv": np.std(lq_values) / np.mean(lq_values)
            }
        },
        "confidence_interval_95": {
            "waiting_time": (
                np.mean(wq_values) - 1.96 * np.std(wq_values) / np.sqrt(num_replications),
                np.mean(wq_values) + 1.96 * np.std(wq_values) / np.sqrt(num_replications)
            ),
            "system_time": (
                np.mean(w_values) - 1.96 * np.std(w_values) / np.sqrt(num_replications),
                np.mean(w_values) + 1.96 * np.std(w_values) / np.sqrt(num_replications)
            )
        }
    }