# Contributing to NEXUS PRIME

Thank you for your interest in contributing to NEXUS PRIME! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [Submitting Changes](#submitting-changes)
- [Coding Standards](#coding-standards)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Enhancements](#suggesting-enhancements)

## Code of Conduct

Be respectful, inclusive, and constructive in all interactions. We are committed to providing a welcoming and harassment-free environment.

## Getting Started

1. Fork the repository
2. Clone your fork locally
3. Create a new branch for your changes
4. Make your changes
5. Submit a pull request

## Development Setup

### Prerequisites
- Python 3.10+
- Git
- 4GB+ RAM (8GB recommended)
- Ollama or LM Studio

### Clone and Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/nexus-prime.git
cd nexus-prime

# Create a virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the setup
./scripts/setup.sh  # or setup_nexus.bat on Windows
```

## Making Changes

### Branch Naming
Use descriptive branch names:
- `feature/description` - for new features
- `fix/description` - for bug fixes
- `docs/description` - for documentation
- `refactor/description` - for code refactoring

Example: `feature/add-memory-persistence`

### Commit Messages
Write clear, descriptive commit messages:

```
[type] Brief description (50 chars max)

Longer explanation if needed. Wrap at 72 characters.
Explain what and why, not how.

Fixes #123
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

### Code Style

- Follow PEP 8 for Python code
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Keep functions focused and modular
- Comment complex logic

Example:

```python
def process_agent_response(response: str) -> dict:
    """
    Process the response from an AI agent.
    
    Args:
        response: The raw response from the agent
        
    Returns:
        dict: Processed response with metadata
        
    Raises:
        ValueError: If response is empty
    """
    if not response:
        raise ValueError("Response cannot be empty")
    
    return {"data": response, "timestamp": datetime.now()}
```

## Submitting Changes

### Pull Request Process

1. **Update documentation** - If your changes affect functionality, update relevant docs
2. **Test your changes** - Ensure everything works locally
3. **Push to your fork** - `git push origin your-branch-name`
4. **Create a Pull Request** - Go to the original repository and click "New Pull Request"
5. **Fill PR template** - Provide clear description and reference issues

### Pull Request Template

```markdown
## Description
Brief description of what this PR does

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update

## Related Issues
Fixes #123

## Testing Done
Describe testing performed

## Screenshots (if applicable)
Add any relevant screenshots
```

## Coding Standards

### Python Standards
- Use type hints where possible
- Follow PEP 8
- Max line length: 100 characters
- Use f-strings for formatting

### File Organization
```
nexus_prime/
├── module_name/
│   ├── __init__.py
│   ├── core.py
│   ├── utils.py
│   └── tests/
│       ├── __init__.py
│       └── test_*.py
```

## Reporting Bugs

### Before Submitting a Bug Report
- Check existing issues to avoid duplicates
- Collect system information (OS, Python version, etc.)
- Provide detailed reproduction steps

### Bug Report Template

```markdown
## Description
Clear description of the bug

## System Information
- OS: Windows/Linux/macOS
- Python version: 3.x.x
- NEXUS PRIME version: x.x.x

## Reproduction Steps
1. Step one
2. Step two
3. Step three

## Expected Behavior
What should happen

## Actual Behavior
What actually happens

## Error Messages/Logs
Include relevant error messages
```

## Suggesting Enhancements

### Enhancement Request Template

```markdown
## Description
Clear description of the enhancement

## Motivation
Why would this be useful?

## Proposed Solution
Your suggested approach

## Alternatives Considered
Other approaches you've considered
```

## Questions?

- Open an issue with your question
- Check existing issues for similar discussions
- Review documentation in the `/docs` folder

---

**Thank you for contributing to NEXUS PRIME!** 🚀

