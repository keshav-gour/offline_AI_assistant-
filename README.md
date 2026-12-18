# ARC - Adaptive Resource-aware Companion

**Intelligence. Anywhere.**

ARC is a research-oriented offline AI assistant designed
to provide private, low-latency and resource-aware AI
on resource-constrained devices.

## Project Objectives

- Fully offline AI inference
- Adaptive model selection
- Hardware-aware optimization
- Model residency-aware routing
- Context-verified semantic caching
- Evidence-aware local knowledge retrieval
- Multilingual support
- Desktop and mobile compatibility

## Technology Stack

- Python 3.11
- Ollama
- llama.cpp
- Qwen3
- Pandas
- Requests
- psutil

## Model Architecture

| Model | Ollama Tag | Intended Role |
|---|---|---|
| ARC Nano | qwen3:0.6b | Lightweight inference |
| ARC Core | qwen3:1.7b | General-purpose inference |
| ARC Pro | qwen3:4b | Experimental reasoning |

## Preliminary Research Results

Hardware: NVIDIA Quadro P2000, 4 GB VRAM.

| Model | Average Warm Latency | Tokens/sec |
|---|---:|---:|
| Nano | 2.38 s | 62.93 |
| Core | 5.86 s | 33.68 |
| Pro | 21.11 s | 12.10 |

A preliminary experiment demonstrated a 63.17%
reduction in response latency through model residency.

These results are exploratory and require further
controlled evaluation. The adaptive routing algorithm
is not yet implemented.

## Installation

Create the Python environment:

    conda create -n arc python=3.11
    conda activate arc
    pip install -r requirements.txt

Install Ollama and download the models:

    ollama pull qwen3:0.6b
    ollama pull qwen3:1.7b
    ollama pull qwen3:4b

## Run ARC

    python arc_engine/llm_client.py

## Run Benchmark

    python research/benchmarks/model_benchmark.py

## Project Status

Currently under active development.

## Developer

Keshav Gour

B.Tech CSE - Artificial Intelligence and Machine Learning

Acropolis Institute of Technology and Research, Indore.
