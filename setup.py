from setuptools import setup, find_packages

setup(
    name="nexus-prime",
    version="0.1.0",
    description="Local-First Autonomous AI Operating Layer",
    author="Nexus Prime Collective",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "aiohttp>=3.9.0",
        "httpx>=0.27.0",
        "pyyaml>=6.0",
    ],
    extras_require={
        "dev": ["pytest>=7.0", "pytest-asyncio>=0.23.0"],
    },
    entry_points={
        "console_scripts": [
            "nexus-prime=nexus_prime.main:main",
        ],
    },
)
