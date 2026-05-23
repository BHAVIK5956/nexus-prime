#!/bin/bash
NEXUS_HOME="${NEXUS_HOME:-$HOME/.nexus-prime}"
echo "This will reset NEXUS PRIME at $NEXUS_HOME"
read -p "Type 'yes' to confirm: " CONFIRM
if [ "$CONFIRM" = "yes" ]; then
    rm -rf "$NEXUS_HOME"
    echo "NEXUS PRIME has been reset."
else
    echo "Cancelled."
fi
