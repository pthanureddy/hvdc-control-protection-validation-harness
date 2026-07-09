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
    G --> H["JSON and Markdown reports"]
```

## Components

- `control.py`: rate-limited current order handling and PI control.
- `filters.py`: reusable low-pass and RMS signal-processing utilities.
- `protection.py`: protection thresholds, latching trips, and breaker close interlocks.
- `simulation.py`: deterministic scenario runner for nominal and fault cases.
- `requirements.py`: requirement evaluators that translate scenario output into pass/fail evidence.
- `validation.py`: suite execution and report writing.

## Why This Structure

Control and protection code normally changes under strict regression expectations. This project keeps the algorithm modules small and testable, then uses scenario-level validation to catch behavior regressions that unit tests alone may miss.

