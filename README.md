# MCP Simple

This project demonstrates how to build an MCP server that provides tools to an LLM-powered host application.

## Overview

- **MCP Server (`mcp_server.py`)**: A server that exposes tools (like a calculator and weather checker) via the MCP standard over stdio.
- **Host Client (`host.py`)**: A client application that connects to the MCP server and an LLM (via Ollama) to answer user queries, intelligently calling tools when needed.

## Features

- **MCP Implementation**: Basic JSON-RPC 2.0 implementation for `tools/list` and `tools/call`.
- **Tools Included**:
  - `add`: A simple calculator for adding two numbers.
  - `weather`: Fetches real-time weather data using the [Open-Meteo API](https://open-meteo.com/).
- **LLM Integration**: Connects to a local Ollama instance (defaulting to `qwen3:8b`) to interpret user requests.

## Prerequisites

- Python 3.x
- [Ollama](https://ollama.com/) running locally
- The `qwen3:8b` model pulled in Ollama (or modify `host.py` to use your preferred model)

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/yourusername/hublish.git
   cd hublish
   ```

2. Install dependencies:
   ```bash
   pip install requests
   ```

## Usage

1. Ensure Ollama is running and the model is available:

   ```bash
   ollama pull qwen3:8b
   ```

2. Run the host application:

   ```bash
   python host.py
   ```

3. Type your query (e.g., "What is the weather in Tokyo?" or "Add 50 and 20").
