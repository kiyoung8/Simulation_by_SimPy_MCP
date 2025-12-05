"""
MCP Schema for M/M/c Queue Simulation System

This schema defines the structured context that will be provided to LLMs
for generating M/M/c queue simulation code (multi-server queuing system).
"""

MMC_SCHEMA = {
    "schema_version": "1.0",
    "system_type": "M/M/c Queue",
    "description": "Multi-server queuing system with Poisson arrivals and exponential service times",

    "parameters": {
        "arrival_rate": {
            "symbol": "λ",
            "description": "Customer arrival rate (customers per unit time)",
            "type": "float",
            "constraints": {
                "min": 0.0,
                "exclusive_min": True
            },
            "example": 8.0
        },
        "service_rate": {
            "symbol": "μ",
            "description": "Service rate per server (customers per unit time per server)",
            "type": "float",
            "constraints": {
                "min": 0.0,
                "exclusive_min": True
            },
            "example": 3.0
        },
        "num_servers": {
            "symbol": "c",
            "description": "Number of parallel servers",
            "type": "integer",
            "constraints": {
                "min": 1
            },
            "example": 4
        },
        "simulation_time": {
            "description": "Duration of simulation run (in time units)",
            "type": "float",
            "default": 10000.0,
            "constraints": {
                "min": 0.0,
                "exclusive_min": True
            }
        },
        "random_seed": {
            "description": "Random seed for reproducibility",
            "type": "integer",
            "optional": True,
            "example": 42
        }
    },

    "system_characteristics": {
        "queue_capacity": "infinite",
        "num_servers": "c (variable, >= 1)",
        "service_discipline": "FIFO",
        "arrival_process": {
            "type": "Poisson",
            "distribution": "Exponential inter-arrival times"
        },
        "service_process": {
            "type": "Exponential",
            "distribution": "Exponential service times (independent per server)"
        },
        "server_behavior": "Parallel servers, customers assigned to first available"
    },

    "performance_metrics": {
        "required": [
            {
                "name": "utilization",
                "symbol": "ρ",
                "description": "Fraction of time each server is busy (on average)",
                "formula": "λ / (c * μ)",
                "type": "float",
                "range": [0.0, 1.0]
            },
            {
                "name": "P0",
                "symbol": "P₀",
                "description": "Probability of empty system (no customers)",
                "formula": "1 / [Σ(k=0 to c-1)((cρ)^k/k!) + (cρ)^c/(c!(1-ρ))]",
                "type": "float",
                "range": [0.0, 1.0]
            },
            {
                "name": "Pc",
                "symbol": "P_c (Erlang C)",
                "description": "Probability that an arriving customer must wait",
                "formula": "((cρ)^c / (c!(1-ρ))) × P₀",
                "type": "float",
                "range": [0.0, 1.0]
            },
            {
                "name": "avg_queue_length",
                "symbol": "L_q",
                "description": "Average number of customers in queue (not including service)",
                "formula": "P_c × ρ / (1 - ρ)",
                "type": "float"
            },
            {
                "name": "avg_waiting_time",
                "symbol": "W_q",
                "description": "Average time customer spends waiting in queue",
                "formula": "L_q / λ",
                "type": "float"
            },
            {
                "name": "avg_system_time",
                "symbol": "W",
                "description": "Average total time customer spends in system",
                "formula": "W_q + 1/μ",
                "type": "float"
            }
        ],
        "optional": [
            {
                "name": "customers_served",
                "description": "Total number of customers served during simulation",
                "type": "integer"
            },
            {
                "name": "avg_num_in_system",
                "symbol": "L",
                "description": "Average number of customers in system (queue + service)",
                "formula": "L_q + λ/μ = L_q + c×ρ",
                "type": "float"
            },
            {
                "name": "server_utilizations",
                "description": "Utilization per individual server",
                "type": "list[float]"
            }
        ]
    },

    "output_requirements": {
        "code_language": "Python",
        "framework": "SimPy",
        "version": ">=4.0",
        "include_visualization": False,
        "include_validation": True,
        "include_theoretical_comparison": True
    },

    "implementation_guidelines": {
        "required_imports": [
            "simpy",
            "numpy",
            "random",
            "math"
        ],
        "class_structure": {
            "config_class": {
                "name": "MMcConfig",
                "type": "dataclass",
                "fields": ["arrival_rate", "service_rate", "num_servers", "simulation_time", "random_seed"]
            },
            "metrics_class": {
                "name": "PerformanceMetrics",
                "type": "dataclass",
                "fields": ["utilization", "P0", "Pc", "avg_queue_length", "avg_waiting_time", "avg_system_time"]
            },
            "simulation_class": {
                "name": "MMcQueue",
                "methods": [
                    {
                        "name": "__init__",
                        "parameters": ["config: MMcConfig"]
                    },
                    {
                        "name": "customer_process",
                        "parameters": ["customer_id: int"],
                        "description": "Process for handling a single customer"
                    },
                    {
                        "name": "arrival_process",
                        "description": "Generate arrivals following Poisson process"
                    },
                    {
                        "name": "run",
                        "returns": "PerformanceMetrics",
                        "description": "Execute simulation and return results"
                    }
                ]
            }
        },
        "simpy_resource_usage": {
            "resource_type": "simpy.Resource",
            "capacity": "num_servers (c)",
            "description": "Use simpy.Resource with capacity=c for multi-server behavior"
        },
        "validation_rules": [
            "arrival_rate must be positive",
            "service_rate must be positive",
            "num_servers must be positive integer",
            "arrival_rate must be less than c × service_rate (stability condition: ρ < 1)",
            "simulation_time must be positive"
        ],
        "error_handling": [
            "Raise ValueError for invalid parameters",
            "Check stability condition before running simulation"
        ]
    },

    "theoretical_validation": {
        "stability_condition": {
            "formula": "ρ = λ / (c × μ) < 1",
            "description": "System must be stable (arrival rate < total service capacity)"
        },
        "little_law": {
            "formula": "L = λ × W",
            "description": "Average number in system equals arrival rate times average time in system"
        },
        "erlang_c_formula": {
            "description": "Probability of waiting (Erlang C)",
            "steps": [
                "1. Calculate ρ = λ/(c×μ)",
                "2. Calculate P₀ = 1 / [Σ(k=0 to c-1)((cρ)^k/k!) + (cρ)^c/(c!(1-ρ))]",
                "3. Erlang C: P_c = ((cρ)^c/(c!(1-ρ))) × P₀"
            ]
        },
        "formulas": {
            "utilization": "λ / (c × μ)",
            "P0": "1 / [Σ(k=0 to c-1)((cρ)^k/k!) + (cρ)^c/(c!(1-ρ))]",
            "erlang_c": "((cρ)^c / (c!(1-ρ))) × P₀",
            "avg_queue_length": "P_c × ρ / (1 - ρ)",
            "avg_num_in_system": "L_q + c × ρ",
            "avg_waiting_time": "L_q / λ",
            "avg_system_time": "W_q + 1/μ"
        },
        "special_case_mm1": {
            "condition": "c = 1",
            "description": "When c=1, M/M/c reduces to M/M/1",
            "formulas": {
                "utilization": "λ / μ",
                "avg_queue_length": "ρ² / (1 - ρ)",
                "avg_waiting_time": "ρ / (μ × (1 - ρ))"
            }
        }
    },

    "example_use_cases": [
        {
            "scenario": "Call center with 4 agents",
            "parameters": {
                "arrival_rate": 8.0,
                "service_rate": 3.0,
                "num_servers": 4,
                "simulation_time": 10000.0
            },
            "expected_utilization": 0.667,
            "description": "ρ = 8/(4×3) = 0.667"
        },
        {
            "scenario": "Hospital triage with 5 nurses",
            "parameters": {
                "arrival_rate": 20.0,
                "service_rate": 5.0,
                "num_servers": 5,
                "simulation_time": 15000.0
            },
            "expected_utilization": 0.8,
            "description": "ρ = 20/(5×5) = 0.8 - high utilization scenario"
        },
        {
            "scenario": "Bank with 6 tellers",
            "parameters": {
                "arrival_rate": 10.0,
                "service_rate": 2.0,
                "num_servers": 6,
                "simulation_time": 10000.0
            },
            "expected_utilization": 0.833,
            "description": "ρ = 10/(6×2) = 0.833"
        },
        {
            "scenario": "Low utilization (many servers)",
            "parameters": {
                "arrival_rate": 5.0,
                "service_rate": 2.0,
                "num_servers": 10,
                "simulation_time": 8000.0
            },
            "expected_utilization": 0.25,
            "description": "ρ = 5/(10×2) = 0.25 - over-provisioned system"
        }
    ],

    "comparison_with_mm1": {
        "description": "Key differences between M/M/c and M/M/1",
        "differences": [
            {
                "aspect": "Servers",
                "mm1": "Single server",
                "mmc": "c parallel servers"
            },
            {
                "aspect": "Utilization",
                "mm1": "ρ = λ/μ",
                "mmc": "ρ = λ/(c×μ)"
            },
            {
                "aspect": "Waiting probability",
                "mm1": "ρ (simple)",
                "mmc": "Erlang C formula (complex)"
            },
            {
                "aspect": "Queue length formula",
                "mm1": "ρ²/(1-ρ)",
                "mmc": "P_c × ρ/(1-ρ)"
            },
            {
                "aspect": "Resource modeling",
                "mm1": "simpy.Resource(capacity=1)",
                "mmc": "simpy.Resource(capacity=c)"
            }
        ],
        "when_to_use_mmc": [
            "Multiple service agents available",
            "Call centers, banks, hospitals",
            "Parallel processing systems",
            "Any system with pooled resources"
        ]
    },

    "literature_references": [
        {
            "author": "Gross, D., Shortle, J.F., Thompson, J.M., & Harris, C.M.",
            "year": 2008,
            "title": "Fundamentals of Queueing Theory",
            "edition": "4th ed.",
            "publisher": "Wiley",
            "relevance": "Comprehensive M/M/c theory and formulas"
        },
        {
            "author": "Erlang, A.K.",
            "year": 1917,
            "title": "Solution of some problems in the theory of probabilities of significance in automatic telephone exchanges",
            "journal": "Post Office Electrical Engineer's Journal",
            "relevance": "Original Erlang C formula derivation"
        },
        {
            "author": "Hillier, F.S. & Lieberman, G.J.",
            "year": 2021,
            "title": "Introduction to Operations Research",
            "edition": "11th ed.",
            "publisher": "McGraw-Hill",
            "relevance": "Practical applications and examples"
        }
    ]
}
