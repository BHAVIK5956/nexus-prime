# ADR-002: Model Routing Strategy

## Status: Accepted

## Context
The system must support multiple local AI backends and models with automatic failover.

## Decision
Implement a provider abstraction layer with capability-based routing.

## Provider Priority
1. Running Ollama instance
2. Installed Ollama (start server)
3. Running LM Studio local server
4. Installed LM Studio
5. Configured compatible local endpoint

## Routing Criteria
- Latency awareness
- RAM availability
- Context window requirements
- Model capability tags
- Current availability
- Hardware constraints

## Fallback Chain
If primary provider fails, automatically try next provider in chain with exponential backoff.
