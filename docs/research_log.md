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

@'

## ARC-EXP-008: Persistent Exact-Match Cache

Date: 29 December 2026

### Objective

Evaluate persistent offline answer retrieval using SQLite
and SHA-256 question fingerprints.

### Experimental Results

- Cache hits: 4
- Cache misses: 3
- Average hit latency: 155.557 ms
- Median hit latency: 98.421 ms
- Average miss latency: 0.724 ms
- Minimum hit latency: 75.674 ms
- Maximum hit latency: 349.713 ms
- Database size: 12,288 bytes
- LLM calls avoided during cache hits: 4
- Persistence after restart: Verified
- Git exclusion of database: Verified

### Observations

Exact-match retrieval successfully distinguished different
questions and preserved the stored answer after restart.

Cache hits exhibited higher latency than cache misses.

A possible cause is the synchronous database transaction
used to update the hit counter.

### Limitations

The experiment contains only seven manually selected queries.
The cache contains one manually approved answer.

The observed hit rate is not representative of real workloads.
No controlled comparison against identical LLM prompts
has yet been performed.

Semantic matching and context verification are not implemented.

### Next Steps

- Automated cache validation
- SQLite transaction profiling
- Cache retrieval optimization
- Integration with the ARC assistant
- Semantic similarity and context verification

'@ | Add-Content -Encoding utf8 docs\research_log.md
## ARC-EXP-009: SQLite Cache Transaction Profiling

Date: 29 December 2026

### Objective

Investigate the latency overhead of persistent cache
retrieval and synchronous hit-counter updates.

### Experimental Configuration

- Database: Temporary SQLite database
- Trials per operation: 30
- Total measurements: 120
- Python version: 3.11.18

### Results

| Operation | Average (ms) | Median (ms) |
|-----------|--------------|-------------|
| Complete cache hit | 4.195063 | 4.104150 |
| Complete cache miss | 0.613793 | 0.606700 |
| Read only | 0.149677 | 0.134950 |
| Update and commit | 3.008927 | 2.904550 |

### Automated Validation

- Calculator tests: 12 passed
- Router tests: 8 passed
- Cache tests: 16 passed
- Total: 36 passed
- Execution time: 0.43 seconds

### Observations

Synchronous hit-counter updates contribute substantial
overhead compared with read-only retrieval.

Optional hit tracking is proposed to reduce unnecessary
database writes during latency-sensitive cache retrieval.

### Limitations

The benchmark uses one stored answer and a temporary
database. Persistent-connection measurements and complete
cache lookups have different measurement boundaries.

Results do not establish performance on large databases,
concurrent workloads or mobile devices.


## ARC-EXP-011: Integrated Hybrid Execution Pipeline

### Objective

Evaluate the integration of deterministic tools,
approved exact-match caching, adaptive model routing
and multilingual abstention within the ARC assistant.

### Results

- Total nonempty requests: 11
- Calculator responses: 1
- Exact-cache responses: 6
- Local LLM responses: 3
- Multilingual abstentions: 1
- Cache errors: 0

### Cache Performance

- Average retrieval latency: 0.585167 ms
- Average end-to-end latency: 0.629 ms
- Minimum retrieval latency: 0.523 ms
- Maximum retrieval latency: 0.662 ms

### Deterministic Tool Performance

- Question: 25 multiplied by 89
- Answer: 2225
- Response time: 0.403 ms

### Model Residency Observation

First Core request:
- TTFT: 3.2157 seconds
- Model load time: 3.0807 seconds
- End-to-end time: 9.700675 seconds

Repeated Core request:
- TTFT: 0.0623 seconds
- Model load time: 0.0175 seconds
- End-to-end time: 7.237617 seconds

Observed TTFT reduction: 98.06 percent.

### Semantic Cache Motivation

The question "What is machine learning?" was answered
using the exact cache in 0.592 milliseconds.

The paraphrased question "Define machine learning"
required local LLM inference, taking 69.213482 seconds.

This motivates semantic equivalence detection and
context-aware cache validation.

### Additional Observation

The Nano model required 60.3042 seconds to load.
The cause of this unusually high loading latency
has not been established.

### Limitations

- Small manually selected workload.
- Only five curated cache entries.
- No controlled comparison between equivalent prompts.
- Different response lengths and model residency states.
- No formal LLM answer accuracy evaluation.
- Repeated-prompt reuse may affect latency measurements.
- Mobile and concurrent workloads remain untested.

### Conclusion

The integrated ARC assistant successfully demonstrated
multiple execution paths and sub-millisecond retrieval
of approved cached answers under the tested conditions.


## ARC-EXP-012: Model-Independent Execution Verification

### Objective

Verify that deterministic tools and approved cached
answers can operate without loading a language model.

### Methodology

All Ollama models were unloaded before starting ARC.
Three selected questions were submitted to the assistant.
Model residency was checked again after execution.

### Results

| Question | Execution Path | Latency (ms) |
|----------|----------------|--------------|
| What is RAM? | Exact Cache | 0.921 |
| What is CPU? | Exact Cache | 0.433 |
| 25 multiplied by 89 | Calculator | 0.109 |

- Total requests: 3
- Successful answers: 3
- LLM inference calls: 0
- Cache errors: 0
- Loaded models before execution: 0
- Loaded models after execution: 0

### Conclusion

ARC successfully answered selected questions without
loading a language model, demonstrating the feasibility
of model-independent execution paths.

### Limitations

Only three selected questions were evaluated.
Energy consumption was not measured.
Internet-disconnected operation was not tested.
The results do not establish general workload performance.

