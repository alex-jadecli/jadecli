# jade/plugins — Plugin System

## Status: Planned for Week 3

## Planned Features
- Plugin base class and registry
- Built-in plugins: ShellTask, DockerTask, HTTPTask

## Boundaries
- Plugins MUST implement the base task interface from jade.core
- MUST NOT modify core engine behavior
- Registry is the only way to add plugins
