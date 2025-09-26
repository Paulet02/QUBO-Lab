# QUBO Lab — Conversion, Embedding, and Meta-Optimization
## QUBO Lab is a modular framework to:

 - Convert combinatorial problems into QUBO with interchangeable conversion schemes.

 - Embed QUBO models onto annealing hardware topologies with configurable strategies.

 - Sample/solve and evaluate quality metrics across the pipeline.

 - Perform meta-optimization over scheme hyperparameters to find the best end-to-end configuration.

 - The design emphasizes plug-in extensibility, reproducible experiments, and comparable metrics across configurations.

## Key Features
 - Clean interfaces for conversion, embedding, and sampling schemes to drop in new methods without touching the core.

 - Standardized artifacts and metrics for consistent evaluation and logging.

 - Orchestrated pipelines (conversion → embedding → sampling) with optional caching and early stopping.

 - Ready for single-objective or multi-objective meta-optimization.

## Project Layout
```
qubo_lab/
  config/
    schema.py              # Config models (e.g., Pydantic) for validation
  core/
    artifacts.py           # Standard artifacts: Qubo, Embedding, Samples
    metrics.py             # Common metric helpers
    registry.py            # Lightweight plugin registry
    runner.py              # Pipeline orchestration
    utils.py               # Seeds, hashing, scaling, reproducibility
  conversion/
    base.py                # ConversionScheme interface
    preprocess.py          # Simplification/fixing rules
    scaling.py             # Q-scaling policies
    penalties.py           # Penalty (M) estimation (e.g., MLB)
    schemes/
      rosenberg_dominant.py
      greedy_cover.py
      ilp_bounded.py
  embedding/
    base.py                # EmbeddingScheme interface
    chain_strength.py      # Chain-strength heuristics
    routing.py             # Chain routing strategies
    schemes/
      minorminer_pegasus.py
      zephyr_balanced.py
  sampling/
    base.py                # Sampler interface
    postprocess.py         # Repair/decoding
    schemes/
      simulated_anneal.py
      dwave_remote.py
  evaluation/
    evaluator.py           # Cross-stage metric aggregation
    reports.py             # Serialization (JSON/CSV) of results
  metaopt/
    search_space.py        # Joint hyperparameter spaces (A,B,C)
    objective.py           # Single/multi-objective scoring
    optimizers/
      bayesopt.py
      evolutive.py
  io/
    loaders.py             # Problem loaders (CNF, graphs, etc.)
    writers.py             # Export QUBO/embeddings
    cache.py               # Artifact caching by config hash
  cli/
    qubo_lab_cli.py        # Command-line entry point
  notebooks/
    examples.ipynb         # End-to-end demos
  tests/
    test_conversion.py
    test_embedding.py
    test_pipeline.py
  pyproject.toml
  README.md
```

## Installation
Requirements: Python 3.10+, NumPy, SciPy. Optional: annealing backends or remote SDKs.

 - Editable install:
 ```bash
 pip install -e .
 ```

## Core Concepts
### ConversionScheme
 - Input: problem instance (e.g., CNF, graph), scheme parameters.

 - Output: Qubo artifact with Q (dense or CSR), linear offset, metadata (variable maps, scaling, penalties).

 - Metrics: node/edge counts, density, degree/clique stats, coefficient distributions, estimated embedding resources.

### EmbeddingScheme
 - Input: logical Q and target topology with scheme parameters.

 - Output: Embedding artifact (logical→chain mapping, chain strengths, resource usage) and optionally an embedded Q.

 - Metrics: chain length stats, total qubits/couplers, connectivity preservation, congestion/dispersion.

### Sampler
 - Input: logical or embedded Q with run parameters.

 - Output: Samples artifact (bitstrings, energies, run info).

 - Metrics: best/median energies, feasible rate, variance, timing, reproducibility.

### Runner
Orchestrates the pipeline {conversion → embedding → sampling}, returns artifacts and stage metrics.

## Quick Start
1) Create a configuration file (JSON/YAML)
```json
{
  "conversion": {
    "name": "rosenberg_dominant",
    "params": {
      "degree_threshold": 2,
      "M_policy": "MLB_abs",
      "scaling": {"policy": "global", "range": [-1, 1]}
    }
  },
  "embedding": {
    "name": "minorminer_pegasus",
    "params": {
      "topology": "Zephyr",
      "chain_policy": "alpha*p95_abs_J",
      "alpha": 2.0,
      "retries": 3
    }
  },
  "sampling": {
    "name": "simulated_anneal",
    "params": {"sweeps": 10000, "shots": 100}
  }
}
```

2) Run from the CLI
```
python -m qubo_lab.cli.qubo_lab_cli --config path/to/config.json
```

The CLI prints aggregated metrics and can store artifacts if caching is enabled.

3) Programmatic usage
```python
from qubo_lab.core.runner import run_pipeline
from qubo_lab.io.loaders import load_problem

problem = load_problem("path/to/instance.cnf")
cfg_conv = {"name": "rosenberg_dominant", "params": {...}}
cfg_emb  = {"name": "minorminer_pegasus", "params": {...}}
cfg_samp = {"name": "simulated_anneal", "params": {...}}

result = run_pipeline(problem, cfg_conv, cfg_emb, cfg_samp)
print(result["metrics"])
```

## Adding New Schemes
### Conversion
1. Create conversion/schemes/new_scheme.py:
```python
from ..base import ConversionScheme
from ...core.artifacts import Qubo
from ...core.registry import register

class MyConverter(ConversionScheme):
    name = "my_converter"
    def build_qubo(self, problem, config):
        # Build Q (CSR or ndarray), offset, meta
        return Qubo(Q=Q, linear_offset=offset, meta=meta)
    def metrics(self, qubo):
        return {"nodes": qubo.Q.shape[0], "edges": int(getattr(qubo.Q, "nnz", (qubo.Q!=0).sum()))}

register("conversion", MyConverter)
```

2. Use "name": "my_converter" in your config.

### Embedding
 - Implement embed() and metrics() in embedding/schemes/*.py and register the class.

### Sampling
 - Implement run() and metrics() in sampling/schemes/*.py and register the class.

No core changes are required—registration makes schemes discoverable.

## Recommended Metrics
### Conversion
 - nodes, edges, density, max_degree, max_clique

 - coef_stats (min/mean/p95/max), saturation after scaling

 - estimated_resources (heuristic post-embedding footprint)

 - penalty_tightness (penalty vs objective magnitudes)

### Embedding
 - chain_length_max/avg/std, qubits_used, couplers_used

 - connectivity_preservation (% logical edges realized)

 - congestion and spatial dispersion

### Sampling
 - energy_min/median/std, feasible_rate

 - time_total and per stage, reproducibility across seeds

 - postprocess_gain (improvement after repair/decoding)

## Meta-Optimization
### Search space
 - Conversion: penalty policy (e.g., |sum| per pair/monomial), auxiliary selection (dominant/greedy/ILP-bounded), scaling policy/range, simplification rules.

 - Embedding: algorithm choice, chain_strength policy and factor, routing strategy, retries, exclusion of low-fidelity hardware.

 - Sampling: schedules, budgets, repetitions.

### Objective
 - Weighted scalarization or multi-objective (e.g., minimize qubits and chain lengths; maximize feasibility and energy quality).

 - Early pruning by Q metrics (size/density) and embedding metrics (chain limits).

### Best practices
 - Fix seeds, replicate runs per configuration to estimate variance.

 - Cache artifacts keyed by configuration hash.

 - Establish thresholds for early stop (e.g., density, chain_length_max).

## Reproducibility and Caching
 - Hash all inputs and configs; store in artifacts.meta.

 - Optionally serialize Q, embedding, and sample statistics for later comparison.

 - Record environment and library versions in run metadata.

## Testing
 - Unit tests for contract compliance:

    - build_qubo returns consistent shapes, types, and avoids unintended densification.

    - embed returns a valid mapping and chain-strength coverage.

    - runner composes stages and propagates metadata/metrics.

## License
MIT (or choose another license).

## Acknowledgments
This framework is designed to make it easy to experiment with QUBO formulations, quadratization penalties, scaling policies, and embeddings on modern annealing topologies, while enabling systematic, reproducible comparisons.