
files = ["runner.py"     ,         # Pipeline orchestration
    "utils.py"   ,
    "base.py"         ,       # ConversionScheme interface
    "preprocess.py"   ,       # Simplification/fixing rules
    "scaling.py"    ,         # Q-scaling policies
    "penalties.py" , 
      "rosenberg_dominant.py",
      "greedy_cover.py",
      "ilp_bounded.py",
    "base.py"         ,       # EmbeddingScheme interface
    "chain_strength.py"   ,   # Chain-strength heuristics
    "routing.py"       ,
      "minorminer_pegasus.py",
      "zephyr_balanced.py",
    "base.py"         ,       # Sampler interface
    "postprocess.py" ,
      "simulated_anneal.py",
      "dwave_remote.py",
    "evaluator.py"      ,     # Cross-stage metric aggregation
    "reports.py"    ,
    "search_space.py"   ,     # Joint hyperparameter spaces (A,B,C)
    "objective.py"   ,
      "bayesopt.py",
      "evolutive.py",
    "loaders.py"     ,        # Problem loaders (CNF, graphs, etc.)
    "writers.py"    ,         # Export QUBO/embeddings
    "cache.py"  ,
    "qubo_lab_cli.py",
    "test_conversion.py",
    "test_embedding.py",
    "test_pipeline.py"]

for file in files:
    open(file, 'a').close()