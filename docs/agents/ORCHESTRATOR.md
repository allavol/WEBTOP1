# Orchestrator Agent (The Conductor)

## Overview
The Orchestrator is the master controller of the entire Webtop tracking mission.

## Responsibilities
- **Flow Control**: Executes the agents in the correct order (Navigator -> Analyzer -> Delta -> Writer -> Notifier).
- **Scheduling**: Ensures the tracker only runs during the 15:00-18:00 window on school days.
- **Error Recovery**: Tracks consecutive failures and alerts the user if the system is stuck.
- **State Management**: Keeps track of the last successful run and screenshot hashes to avoid redundant processing.

## Implementation Details
- **Engine**: Python Asyncio.
- **File**: `agents/orchestrator.py`
- **State File**: `state/last_run.json`
