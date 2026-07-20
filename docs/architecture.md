# Architecture

The harness separates control, protection, simulation, and validation responsibilities so each layer can be tested independently.

```mermaid
flowchart LR
    A["Scenario inputs"] --> B["Signal filtering"]
    B --> C["PI current controller"]
    C --> D["Simplified converter plant"]
    D --> E["Protection relay"]
    E --> F["Interlocking logic"]
    D --> G["Requirement evaluators"]
    E --> G
    I["Controlled requirements register"] --> J["Governance and traceability join"]
    G --> J
    J --> H["JSON, Markdown, matrix CSV, and KPI CSV"]
```

## Components

- `control.py`: rate-limited current order handling and PI control.
- `filters.py`: reusable low-pass and RMS signal-processing utilities.
- `protection.py`: protection thresholds, latching trips, and breaker close interlocks.
- `simulation.py`: deterministic scenario runner for nominal and fault cases.
- `requirements.py`: requirement evaluators that translate scenario output into pass/fail evidence.
- `governance.py`: controlled-register validation, traceability joins, and KPI calculations.
- `validation.py`: suite execution and tool-neutral report writing.

## Why This Structure

Control and protection code normally changes under strict regression expectations. This project keeps the algorithm modules small and testable, then uses scenario-level validation to catch behavior regressions that unit tests alone may miss.

The governance layer remains separate from the engineering evaluators. This allows register quality, lifecycle attributes, and reporting logic to be tested without changing the simulated control or protection behavior.
