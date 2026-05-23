#!/bin/bash
cd "$(dirname "$0")/.."
python3 -m nexus_prime.main --mode web --port 7860
