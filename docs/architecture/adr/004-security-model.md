# ADR-004: Security Model

## Status: Accepted

## Context
Local AI systems still need security, especially with tool execution and web access.

## Decision
Defense-in-depth with safe defaults:

- RBAC with Admin/User/Guest/Service roles
- API key authentication (SHA-256 hashed)
- Command pattern blocking (rm -rf, mkfs, etc.)
- Prompt injection detection for web/file/tool inputs
- Path restriction to allowed directories
- Sandboxed code execution
- Audit logging for all security-relevant events
- Dangerous capabilities disabled by default
- Computer control disabled by default
