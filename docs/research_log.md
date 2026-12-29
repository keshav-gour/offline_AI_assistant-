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

## ARC-EXP-006: Local API Connection Latency Optimization

**Date:** 18 December 2026

### Objective

Identify the source of excessive routing latency in the ARC Adaptive Intelligence Engine.

### Experimental Method

Five measurements were collected for each monitoring operation using Python's high-resolution performance counter.

### Results

| Operation | Average (s) | Minimum (s) | Maximum (s) |
|---|---:|---:|---:|
| RAM monitoring | 0.000083 | 0.000047 | 0.000181 |
| CPU monitoring | 0.100839 | 0.100594 | 0.101271 |
| Battery monitoring | 0.000007 | 0.000003 | 0.000022 |
| Localhost API | 2.045621 | 2.026244 | 2.071222 |
| IPv4 API | 0.015717 | 0.013234 | 0.018235 |

### Findings

- Localhost API communication was the dominant measured source of routing overhead.
- Direct IPv4 communication achieved approximately 130.15 times faster API response.
- Average API latency decreased by approximately 99.23%.
- Approximately 2.03 seconds were saved per measured API request.

### Proposed Optimization

- Direct IPv4 loopback communication.
- Persistent HTTP sessions.
- Non-blocking CPU monitoring.
- Resource snapshot caching with a five-second TTL.
- Fresh model residency checks.

### Limitations

The underlying cause of the localhost connection delay has not been independently verified. The experiment was performed on one Windows device with five trials per operation. The observed improvement is an implementation-level optimization rather than a novel AI algorithm. End-to-end performance improvements require additional measurement.

## ARC-EXP-007: Resource Monitoring and Routing Optimization

**Date:** 18 December 2026

### Implemented Optimizations

- Direct IPv4 loopback communication.
- Persistent HTTP sessions for model residency checks.
- Non-blocking CPU monitoring.
- GPU resource monitoring using NVIDIA SMI.
- Resource snapshot caching with a five-second TTL.

### Experimental Results

| Metric | Measured latency |
|---|---:|
| Fresh resource snapshot | 70.673 ms |
| Cached resource snapshot | Approximately 1 μs |
| Model residency check | 3.318 ms |
| Cached complete device status | 1.095 ms |
| Deterministic calculator | 0.440 ms |
| Resident model routing | 59.2 ms |
| Resident model first-token latency | 122.7 ms |

### Findings

The optimized architecture substantially reduced local communication and resource-monitoring overhead. Model residency-aware routing successfully reused the loaded Core model.

### Limitations

The experiments were conducted on a single Windows device. Some before-and-after prompts differed, and the measurements were not collected under fully controlled conditions. Cached monitoring results do not represent fresh resource collection costs. GPU-aware model selection and multilingual reliability remain under development.