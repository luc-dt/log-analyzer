# Intelligent Log Analyzer

## Overview
Engineers waste critical time manually reading log files. In production systems, logs can span thousands of lines. Finding the relevant errors, understanding root causes, and knowing how to fix them is slow, tedious work when done by eye.

This CLI tool automates root-cause analysis by passing log data to a local LLM, acting as a first responder for debugging.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        CLI (argparse)                       │
│                  --log <file>  --question <?>               │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                      read_log()                             │
│              Opens file with context manager                │
│                  Returns raw string                         │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                     analyze_log()                           │
│                                                             │
│   Builds prompt (default analysis OR custom question)       │
│   Constructs JSON payload → model, prompt, stream=True      │
│                                                             │
└─────────────────────────┬───────────────────────────────────┘
                          │  HTTP POST
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              Ollama API (localhost:11434)                    │
│                   Model: Mistral 7B                         │
│               100% local — no data leaves machine           │
└─────────────────────────┬───────────────────────────────────┘
                          │  stream=True
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                   Streaming Response                        │
│         iter_lines() → json.loads() → .get("response")     │
│              print(chunk, end="", flush=True)               │
└─────────────────────────────────────────────────────────────┘
```

## Business Requirements

### Functional Requirements
* **Seamless CLI Input:** Accepts any log file as input directly from the command line.
* **Automated Root-Cause Analysis:** Analyzes the provided log file for errors, stack traces, and anomalies automatically.
* **Human-Readable Insights:** Translates cryptic log lines into clear, actionable explanations of what went wrong.
* **Custom Questions (`--question`):** Allows the user to override default behavior and ask specific, custom questions about the logs.
* **Real-Time Streaming:** Streams results back to the terminal token-by-token, ensuring the user doesn't have to wait silently for a long generation to finish.

### Non-Functional Requirements
* **Strict Data Privacy (100% Local):** Production logs frequently contain sensitive data (PII, user IDs, IPs, internal endpoints). Sending them to a third-party cloud API like OpenAI is a strict security and compliance risk. This tool uses **Ollama** to run models entirely on your local machine. The data never leaves your hardware.
* **Low-Latency UX:** Optimized to be fast enough to be useful interactively during a live outage or debugging session.
* **Resilience & Graceful Failures:** Anticipates bad inputs (missing files, disconnected local APIs) and fails gracefully with clear, actionable error messages rather than raw Python tracebacks.

## Tech Stack
* **Python 3.x**
* **argparse** — CLI generation and argument validation
* **requests** — HTTP streaming connection to the local model
* **Ollama + Mistral 7B** — 100% local, privacy-preserving LLM inference

## Prerequisites

1. Install [Ollama](https://ollama.com)
2. Pull the Mistral model:
```bash
ollama pull mistral
```
3. Install Python dependencies:
```bash
pip install requests
```

## Usage

**Default analysis (summary + root cause + recommendations):**
```bash
python smartlog.py --log /path/to/production.log
```

**Custom question about the log:**
```bash
python smartlog.py --log /path/to/production.log --question "What is the structure of these logs?"
```

## Project Structure

```
log-analyzer/
├── smartlog.py        # Main CLI tool
├── 2026-01-01.log     # Sample log file for testing
└── README.md
```

## Pipeline Flow

| Stage | Function | Description |
|-------|----------|-------------|
| 1 | `argparse` | Parses `--log` and `--question` from CLI |
| 2 | `read_log()` | Reads log file safely via `with open()` |
| 3 | `analyze_log()` | Builds prompt, POSTs to Ollama, streams response |