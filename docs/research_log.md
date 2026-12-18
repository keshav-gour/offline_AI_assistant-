# ARC Research Log

## Experiment ARC-EXP-001

**Date:** 17 December 2026

**Objective:** Evaluate initial local LLM inference performance on resource-constrained hardware.

### Experimental Configuration

- GPU: NVIDIA Quadro P2000
- VRAM: 4 GB
- Model: Qwen3 1.7B
- Inference engine: Ollama / llama.cpp
- Context window: 2048 tokens
- Temperature: 0.2
- Maximum generated tokens: 256
- Thinking mode: Disabled in API request

### Observed Results

| Metric | Value |
|---|---:|
| Total response duration | 22.02 seconds |
| Model loading duration | 19.68 seconds |
| Generation duration | 2.08 seconds |
| Input tokens | 30 |
| Generated tokens | 91 |
| Generation throughput | 43.66 tokens/second |
| Model loading overhead | 89.37% |

### Observation

The initial inference experiment indicates that model-loading overhead dominates total response latency.

### Research Hypothesis

A model residency-aware execution strategy may reduce end-to-end inference latency by avoiding unnecessary model loading and switching operations.

### Limitations

This observation is based on a single inference request. Repeated controlled experiments are required to validate the hypothesis and establish reproducible results.

### Next Experiment

Compare cold-start and warm-start inference performance under identical model and generation settings.


## Experiment ARC-EXP-002: Cold-Start and Warm-Start Inference

### Objective

Investigate the effect of model residency on inference latency in a resource-constrained offline AI environment.

### Hardware and Software

- GPU: NVIDIA Quadro P2000
- VRAM: 4 GB
- Model: Qwen3 1.7B
- Inference engine: Ollama / llama.cpp
- Context window: 2048 tokens

### Experimental Results

| Trial | Total latency (s) | Load time (s) | Tokens/sec |
|---|---:|---:|---:|
| Cold start | 6.20 | 3.97 | 43.38 |
| Warm start 1 | 2.63 | 0.02 | 43.53 |
| Warm start 2 | 2.10 | 0.02 | 43.76 |
| Warm start 3 | 2.12 | 0.01 | 43.23 |

### Calculated Results

- Average warm-start latency: 2.2833 seconds
- Average warm-start loading time: 0.0167 seconds
- Observed latency reduction: 63.17%
- Observed speedup: 2.72 times
- Observed model-loading time reduction: 99.58%
- Mean generation throughput: 43.475 tokens/second

### Observation

The preliminary experiment indicates that retaining the language model in memory substantially reduces model-loading overhead while maintaining relatively stable generation throughput.

### Proposed Research Direction

Develop a Model Residency-Aware Routing algorithm that considers model-switching overhead, expected output length, available device resources and answer-quality requirements before selecting an inference model.

### Limitations

The experiment contains one cold-start trial and three warm-start trials. Output token counts differ across trials. Repeated prompts may benefit from prompt caching. Operating system caching and background resource utilization were not controlled.

Further experiments are required before establishing generalizable performance improvements or research novelty.