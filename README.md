# Schema Mapping Agent

A lightweight Python package that maps dataset column names to canonical names using user-defined aliases.

## Install for local development

```bash
pip install schema_mapper 
```

## Quick start

```python
from schema_mapper import SchemaMappingAgent

aliases = {
    "nitrogen": ["n", "soil_n", "nitrogen_content"],
    "rainfall": ["rain", "precipitation"],
}

agent = SchemaMappingAgent(aliases=aliases)
results = agent.map_schema(["Soil_N", "rainfall_total", "soil_moisture"])

for result in results:
    print(result)
```

## Run the example

From the project root:

```bash
python examples/basic_usage.py
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Build the package

```bash
python -m pip install build
python -m build
```

Exact matches receive the configured exact score. Partial matches are suggestions and are flagged for review by default. Unknown or ambiguous columns are also flagged. Scores are heuristic match scores, not calibrated probabilities.
