# jade/core — DAG Engine

## Files
- models.py — Core dataclasses (TaskState, FlowState, TaskConfig, TaskResult)
- decorators.py — @flow and @task decorator definitions
- dag.py — DAG construction, dependency tracking, topological sort
- executor.py — Sequential (and future parallel) task executor
- state.py — Task/flow state machine with valid transitions

## Interfaces
- `@task(name, retries, timeout)` — Wraps a callable as a JadeFlow task
- `@flow(name, schedule)` — Wraps a function that defines a DAG
- `DAG.resolve()` — Returns topologically sorted execution order
- `SequentialExecutor.run(dag, context)` — Executes DAG tasks in order

## Boundaries
- MUST NOT import from jade.cli, jade.api, or jade.db
- MUST NOT perform I/O except through the executor
- All state changes go through the state machine
