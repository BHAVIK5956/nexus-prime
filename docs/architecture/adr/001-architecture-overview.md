# ADR-001: Architecture Overview

## Status: Accepted

## Context
NEXUS PRIME needs to be a local-first autonomous AI operating layer that runs on low-end hardware with zero paid APIs.

## Decision
Adopt a modular, event-driven architecture with specialized cognitive agents.

## Architecture Layers

### 1. Core Layer
- **Runtime**: Lifecycle management, checkpointing, recovery
- **Event Bus**: Async event-driven communication
- **Model Orchestration**: Multi-provider abstraction (Ollama, LM Studio)
- **Scheduler**: Priority-based task scheduling with bounded concurrency

### 2. Agent Layer
- **Router**: Classifies and routes tasks
- **Planner**: Decomposes tasks into structured plans
- **Executor**: Executes tasks using tools and model calls
- **Verifier**: Validates execution results
- **Critic**: Reviews plans for safety and quality
- **Memory Curator**: Manages memory operations
- **Summarizer**: Compresses content
- **Recovery**: Handles failures and recovery strategies
- **Optimization**: Monitors and optimizes performance
- **Orchestrator**: Coordinates all agents

### 3. Memory Layer
- **Short-term**: Bounded in-memory working context
- **Episodic**: Timestamped events and experiences
- **Semantic**: Facts and knowledge with confidence scoring
- **Procedural**: Reusable workflows with success tracking

### 4. Tool Layer
- **Registry**: Tool registration, validation, audit
- **Built-in**: Web fetch, file ops, shell, code execution
- **Sandboxed**: Permission-gated execution

### 5. Security Layer
- **Auth**: RBAC with API key authentication
- **Policies**: Command safety, injection detection, path validation
- **Audit**: Structured audit logging

### 6. Interface Layer
- **CLI**: Interactive command-line interface
- **Web UI**: Streaming chat, task timeline, diagnostics
- **REST API**: HTTP endpoints for all operations
- **WebSocket**: Real-time bidirectional communication

## Consequences
- Modular design allows independent evolution of components
- Event-driven architecture enables loose coupling
- Agent specialization enables sophisticated cognition
- Security is defense-in-depth with safe defaults
