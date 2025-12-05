"""
MCP Schema for Matrix Production System (MPS) Simulation

Based on the MPS definition from:
- Greschke et al. (2014) - Matrix structures for high volumes and flexibility
- Schönemann et al. (2015) - Simulation of matrix-structured manufacturing systems
- KTH Master Thesis (2025) - Feasibility Study of Scheduling in MPS Using LLMs

Key MPS Characteristics:
- Grid layout of machines (e.g., 3×2, 4×2, 5×3)
- Material Handling Vehicles (MHV/AGV) for transport
- Task-machine eligibility mapping
- Post-task buffer capacity constraints
- Transport delays based on physical distances
"""

MPS_SCHEMA = {
    "schema_version": "2.0",
    "system_type": "Matrix Production System",
    "description": "Manufacturing simulation with grid layout, MHV transport, and buffer constraints",

    "parameters": {
        "layout": {
            "description": "Grid layout definition for machine placement",
            "type": "object",
            "structure": {
                "rows": "Number of rows in the grid",
                "cols": "Number of columns in the grid",
                "machine_positions": "Dictionary mapping machine_id to (row, col) coordinates"
            },
            "example": {
                "rows": 3,
                "cols": 2,
                "machine_positions": {
                    "M1": [0, 0], "M2": [0, 1],
                    "M3": [1, 0], "M4": [1, 1],
                    "M5": [2, 0], "M6": [2, 1]
                }
            }
        },
        "machines": {
            "description": "List of machines with their eligible tasks",
            "type": "array",
            "items": {
                "id": {"description": "Machine identifier (e.g., M1)", "type": "string"},
                "name": {"description": "Machine name", "type": "string"},
                "eligible_tasks": {"description": "List of tasks this machine can perform", "type": "array"},
                "capacity": {"description": "Number of jobs machine can process simultaneously", "type": "integer", "default": 1}
            },
            "example": [
                {"id": "M1", "name": "Machine 1", "eligible_tasks": ["T1", "T4"], "capacity": 1},
                {"id": "M2", "name": "Machine 2", "eligible_tasks": ["T2", "T5"], "capacity": 1}
            ]
        },
        "tasks": {
            "description": "List of tasks with processing times",
            "type": "array",
            "items": {
                "id": {"description": "Task identifier (e.g., T1)", "type": "string"},
                "processing_time": {"description": "Time to complete this task", "type": "float"}
            },
            "example": [
                {"id": "T1", "processing_time": 20},
                {"id": "T2", "processing_time": 25},
                {"id": "T3", "processing_time": 30}
            ]
        },
        "products": {
            "description": "Product types with task sequences",
            "type": "array",
            "items": {
                "id": {"description": "Product type identifier (e.g., A, B)", "type": "string"},
                "task_sequence": {"description": "Ordered list of tasks to complete", "type": "array"},
                "quantity": {"description": "Number of units to produce", "type": "integer", "default": 1}
            },
            "example": [
                {"id": "A", "task_sequence": ["T1", "T3", "T4", "T6"], "quantity": 3},
                {"id": "B", "task_sequence": ["T1", "T2", "T4", "T5"], "quantity": 3}
            ]
        },
        "mhv": {
            "description": "Material Handling Vehicle configuration",
            "type": "object",
            "structure": {
                "count": {"description": "Number of MHVs available", "type": "integer"},
                "speed": {"description": "MHV speed in meters per second", "type": "float"},
                "ids": {"description": "List of MHV identifiers", "type": "array"}
            },
            "example": {
                "count": 3,
                "speed": 1.0,
                "ids": ["H1", "H2", "H3"]
            }
        },
        "grid_distance": {
            "description": "Distance between adjacent machines in the grid (meters)",
            "type": "float",
            "default": 15.0,
            "example": 15.0
        },
        "buffer_capacity": {
            "description": "Post-task buffer capacity per machine",
            "type": "integer",
            "default": 2,
            "constraints": {"min": 1},
            "example": 2
        },
        "max_buffer_time": {
            "description": "Maximum time a job can wait in buffer",
            "type": "float",
            "default": 10.0,
            "example": 10.0
        }
    },

    "constraints": {
        "task_precedence": {
            "description": "Tasks must be executed in the order defined by task_sequence",
            "mandatory": True
        },
        "machine_eligibility": {
            "description": "A task can only be assigned to machines that have it in eligible_tasks",
            "mandatory": True
        },
        "disjunctive_machine": {
            "description": "A machine can only process one task at a time (no overlap)",
            "mandatory": True
        },
        "mhv_transport_required": {
            "description": "All inter-machine movements must use MHV",
            "mandatory": True
        },
        "transport_delay": {
            "description": "Transport time = Manhattan distance / MHV speed",
            "mandatory": True,
            "formula": "transport_time = (|x1-x2| + |y1-y2|) * grid_distance / mhv_speed"
        },
        "mhv_availability": {
            "description": "MHV must be available before transport can begin",
            "mandatory": True
        },
        "mhv_repositioning": {
            "description": "MHV must travel from last drop-off to next pick-up location",
            "mandatory": True
        },
        "no_mhv_overlap": {
            "description": "Each MHV can only handle one transport at a time",
            "mandatory": True
        },
        "buffer_capacity": {
            "description": "Each machine's post-task buffer has limited capacity",
            "mandatory": True,
            "behavior": "If buffer is full, task completion is blocked until space is freed"
        }
    },

    "performance_metrics": {
        "primary": [
            {
                "name": "makespan",
                "symbol": "C_max",
                "description": "Total time to complete all jobs",
                "type": "float",
                "unit": "seconds",
                "objective": "minimize"
            }
        ],
        "secondary": [
            {
                "name": "machine_utilization",
                "symbol": "U_m",
                "description": "Percentage of time each machine is busy",
                "type": "dict[str, float]",
                "unit": "percentage"
            },
            {
                "name": "mhv_utilization",
                "symbol": "U_h",
                "description": "Percentage of time each MHV is busy",
                "type": "dict[str, float]",
                "unit": "percentage"
            },
            {
                "name": "buffer_utilization",
                "symbol": "U_b",
                "description": "Average buffer usage per machine",
                "type": "dict[str, float]",
                "unit": "percentage"
            },
            {
                "name": "total_transport_time",
                "description": "Total time spent on MHV transport",
                "type": "float",
                "unit": "seconds"
            },
            {
                "name": "total_waiting_time",
                "description": "Total time jobs spend waiting (in buffer or for MHV)",
                "type": "float",
                "unit": "seconds"
            }
        ]
    },

    "output_format": {
        "task_schedule": {
            "description": "Complete task schedule with timing",
            "columns": ["job", "task", "machine", "start_time", "end_time", "duration"],
            "example": [
                {"job": "A0", "task": "T1", "machine": "M1", "start_time": 0, "end_time": 20, "duration": 20}
            ]
        },
        "buffer_schedule": {
            "description": "Buffer usage schedule",
            "columns": ["job", "task", "machine", "start_time", "end_time", "duration"],
            "example": [
                {"job": "A0", "task": "T1", "machine": "M1", "start_time": 20, "end_time": 25, "duration": 5}
            ]
        },
        "mhv_schedule": {
            "description": "MHV transport schedule",
            "columns": ["mhv", "job", "from_machine", "to_machine", "depart_time", "arrive_time", "duration"],
            "example": [
                {"mhv": "H1", "job": "A0", "from_machine": "M1", "to_machine": "M3", "depart_time": 25, "arrive_time": 40, "duration": 15}
            ]
        }
    },

    "implementation_guidelines": {
        "simulation_approach": "Discrete Event Simulation using SimPy",
        "required_imports": [
            "simpy",
            "numpy",
            "random",
            "dataclasses"
        ],
        "class_structure": {
            "MPSConfig": "Configuration dataclass with all parameters",
            "Machine": "Machine entity with buffer and processing logic",
            "MHV": "Material Handling Vehicle with transport and repositioning",
            "Job": "Job/product entity tracking progress through system",
            "MPSSimulation": "Main simulation orchestrator"
        },
        "key_processes": [
            "job_process: Process a job through its task sequence",
            "transport_process: Handle MHV transport between machines",
            "buffer_management: Track and enforce buffer constraints"
        ],
        "distance_calculation": {
            "method": "Manhattan distance",
            "formula": "distance = grid_distance * (|row1 - row2| + |col1 - col2|)",
            "example": "M1(0,0) to M4(1,1) = 15 * (1 + 1) = 30 meters"
        }
    },

    "example_configurations": [
        {
            "name": "Base MPS Setup (3×2)",
            "description": "Standard configuration from literature",
            "parameters": {
                "layout": {
                    "rows": 3, "cols": 2,
                    "machine_positions": {
                        "M1": [0, 0], "M2": [0, 1],
                        "M3": [1, 0], "M4": [1, 1],
                        "M5": [2, 0], "M6": [2, 1]
                    }
                },
                "machines": [
                    {"id": "M1", "eligible_tasks": ["T1", "T4"]},
                    {"id": "M2", "eligible_tasks": ["T2", "T5"]},
                    {"id": "M3", "eligible_tasks": ["T3", "T6"]},
                    {"id": "M4", "eligible_tasks": ["T1", "T5"]},
                    {"id": "M5", "eligible_tasks": ["T2", "T3"]},
                    {"id": "M6", "eligible_tasks": ["T4", "T6"]}
                ],
                "tasks": [
                    {"id": "T1", "processing_time": 20},
                    {"id": "T2", "processing_time": 25},
                    {"id": "T3", "processing_time": 30},
                    {"id": "T4", "processing_time": 30},
                    {"id": "T5", "processing_time": 35},
                    {"id": "T6", "processing_time": 40}
                ],
                "products": [
                    {"id": "A", "task_sequence": ["T1", "T3", "T4", "T6"], "quantity": 3},
                    {"id": "B", "task_sequence": ["T1", "T2", "T4", "T5"], "quantity": 3},
                    {"id": "C", "task_sequence": ["T2", "T3", "T5", "T6"], "quantity": 3}
                ],
                "mhv": {"count": 3, "speed": 1.0, "ids": ["H1", "H2", "H3"]},
                "grid_distance": 15.0,
                "buffer_capacity": 2
            }
        },
        {
            "name": "Extended MPS (5 product types)",
            "description": "Scenario B from experiments - increased product diversity",
            "parameters": {
                "layout": {
                    "rows": 3, "cols": 2,
                    "machine_positions": {
                        "M1": [0, 0], "M2": [0, 1],
                        "M3": [1, 0], "M4": [1, 1],
                        "M5": [2, 0], "M6": [2, 1]
                    }
                },
                "machines": [
                    {"id": "M1", "eligible_tasks": ["T1", "T2"]},
                    {"id": "M2", "eligible_tasks": ["T3", "T4"]},
                    {"id": "M3", "eligible_tasks": ["T5", "T6"]},
                    {"id": "M4", "eligible_tasks": ["T1", "T3"]},
                    {"id": "M5", "eligible_tasks": ["T2", "T5"]},
                    {"id": "M6", "eligible_tasks": ["T4", "T6"]}
                ],
                "tasks": [
                    {"id": "T1", "processing_time": 20},
                    {"id": "T2", "processing_time": 25},
                    {"id": "T3", "processing_time": 30},
                    {"id": "T4", "processing_time": 30},
                    {"id": "T5", "processing_time": 35},
                    {"id": "T6", "processing_time": 40}
                ],
                "products": [
                    {"id": "A", "task_sequence": ["T1", "T3", "T4", "T6"], "quantity": 1},
                    {"id": "B", "task_sequence": ["T1", "T2", "T4", "T5"], "quantity": 1},
                    {"id": "C", "task_sequence": ["T2", "T3", "T5", "T6"], "quantity": 1},
                    {"id": "D", "task_sequence": ["T6", "T5", "T1", "T3"], "quantity": 1},
                    {"id": "E", "task_sequence": ["T4", "T2", "T5", "T1"], "quantity": 1}
                ],
                "mhv": {"count": 5, "speed": 1.0, "ids": ["H1", "H2", "H3", "H4", "H5"]},
                "grid_distance": 15.0,
                "buffer_capacity": 2
            }
        },
        {
            "name": "Large MPS (4×2)",
            "description": "Scenario C from experiments - larger layout",
            "parameters": {
                "layout": {
                    "rows": 4, "cols": 2,
                    "machine_positions": {
                        "M1": [0, 0], "M2": [0, 1],
                        "M3": [1, 0], "M4": [1, 1],
                        "M5": [2, 0], "M6": [2, 1],
                        "M7": [3, 0], "M8": [3, 1]
                    }
                },
                "machines": [
                    {"id": "M1", "eligible_tasks": ["T1", "T4"]},
                    {"id": "M2", "eligible_tasks": ["T2", "T5"]},
                    {"id": "M3", "eligible_tasks": ["T3", "T6"]},
                    {"id": "M4", "eligible_tasks": ["T1", "T7"]},
                    {"id": "M5", "eligible_tasks": ["T2", "T3"]},
                    {"id": "M6", "eligible_tasks": ["T4", "T6"]},
                    {"id": "M7", "eligible_tasks": ["T5", "T8"]},
                    {"id": "M8", "eligible_tasks": ["T7", "T8"]}
                ],
                "tasks": [
                    {"id": "T1", "processing_time": 20},
                    {"id": "T2", "processing_time": 25},
                    {"id": "T3", "processing_time": 30},
                    {"id": "T4", "processing_time": 30},
                    {"id": "T5", "processing_time": 35},
                    {"id": "T6", "processing_time": 40},
                    {"id": "T7", "processing_time": 60},
                    {"id": "T8", "processing_time": 60}
                ],
                "products": [
                    {"id": "A", "task_sequence": ["T1", "T3", "T7", "T6"], "quantity": 3},
                    {"id": "B", "task_sequence": ["T2", "T4", "T5", "T8"], "quantity": 3},
                    {"id": "C", "task_sequence": ["T1", "T2", "T3", "T4"], "quantity": 3}
                ],
                "mhv": {"count": 4, "speed": 1.0, "ids": ["H1", "H2", "H3", "H4"]},
                "grid_distance": 15.0,
                "buffer_capacity": 2
            }
        }
    ],

    "literature_references": [
        {
            "author": "Greschke, P., Schönemann, M., Thiede, S., & Herrmann, C.",
            "year": 2014,
            "title": "Matrix structures for high volumes and flexibility in production systems",
            "venue": "Procedia CIRP",
            "doi": "10.1016/j.procir.2014.02.040",
            "relevance": "Foundational definition of Matrix Production Systems"
        },
        {
            "author": "Schönemann, M., Herrmann, C., Greschke, P., & Thiede, S.",
            "year": 2015,
            "title": "Simulation of matrix-structured manufacturing systems",
            "venue": "Journal of Manufacturing Systems",
            "doi": "10.1016/j.jmsy.2015.09.002",
            "relevance": "Simulation methodology for MPS"
        },
        {
            "author": "Nielsen, C.P., Avhad, A., Schou, C., & da Silva, E.R.",
            "year": 2023,
            "title": "Control system architecture for matrix-structured manufacturing systems",
            "venue": "Computers in Industry",
            "doi": "10.1016/j.compind.2023.103851",
            "relevance": "Control and scheduling in MPS"
        },
        {
            "author": "Tiruvallur Devendar, R.",
            "year": 2025,
            "title": "Feasibility Study of Scheduling in Matrix Production Systems Using Large Language Models",
            "venue": "KTH Master Thesis",
            "relevance": "LLM-based scheduling experiments and CP model definition"
        }
    ]
}
