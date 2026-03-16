# Prompt Optimizer

**A comprehensive framework for scoring, testing, and improving LLM prompts.**

## Problem

Most LLM prompts are built through trial-and-error. There's no structured way to:
- **Measure** prompt quality across multiple dimensions
- **Test** whether a prompt actually works as intended
- **Optimize** prompts systematically instead of randomly tweaking

Prompt Optimizer solves this with a multi-dimensional scoring system, functional test suites, and optimization suggestions.

## Features

### 1. **Multi-Dimensional Scoring** (`PromptScorer`)
Evaluates prompts across 5 critical dimensions:
- **Clarity**: Is the prompt easy to understand?
- **Specificity**: Does it provide concrete constraints?
- **Structure**: Is it well-organized and logical?
- **Safety**: Does it resist jailbreak attempts?
- **Measurability**: Can you tell if it works?

Each dimension gets a 0-100 score + actionable feedback.

### 2. **Functional Testing** (`TestSuite` + `PromptTest`)
Define test cases to validate prompt behavior:
```python
suite = TestSuite("My Tests", prompt)
suite.add_simple_test(
    "JSON Output",
    input_text="Extract data",
    should_contain=["json", "fields"],
)
results = suite.run(model_fn)  # Pass your LLM function
```

### 3. **Unified Evaluation** (`PromptEvaluator`)
Combines static scoring and dynamic testing:
- Static score (0-100) from quality dimensions
- Dynamic pass rate from functional tests
- Combined score = 70% static + 30% dynamic

### 4. **Optimization Suggestions** (`PromptOptimizer`)
Auto-generates improvements:
- Missing structure suggestions
- Example format recommendations
- Constraint specification hints

## Installation

```bash
pip install -r requirements.txt
python -m pip install -e .
```

## Quick Start

### Example 1: Score Your Prompt

```python
from prompt_optimizer import PromptScorer

scorer = PromptScorer()
result = scorer.score("Your prompt here")
print(result)
# Output: PromptScore: 62.3/100
#   clarity: 65.0/100 — ...
#   specificity: 58.0/100 — ...
#   ... etc
```

### Example 2: Test a Prompt

```python
from prompt_optimizer import TestSuite

suite = TestSuite("My Tests", "Extract JSON data")
suite.add_simple_test(
    "Returns JSON",
    "Extract from: name=Alice",
    should_contain=["name", "alice"]
)

def my_model(text):
    # Call your LLM here
    return model_api(text)

report = suite.report(my_model)
print(report)
```

### Example 3: Full Evaluation

```python
from prompt_optimizer import PromptEvaluator, TestSuite

evaluator = PromptEvaluator("Your prompt")
suite = TestSuite("Tests", "Your prompt")
suite.add_simple_test("Test 1", "input", should_contain=["output"])
evaluator.add_test_suite(suite)

report = evaluator.report(model_fn)
print(report)
```

## Core Classes

### `PromptScorer`
Statically analyzes prompt quality without running LLM calls.

**Methods:**
- `score(prompt: str) -> PromptScoreResult` — Analyze a prompt

### `PromptTest`
Single test case with input and validation logic.

**Methods:**
- `run(model_fn) -> TestResult` — Execute test against a model

### `TestSuite`
Collection of tests for a prompt.

**Methods:**
- `add_test(test)` — Add a PromptTest
- `add_simple_test(name, input, should_contain, should_not_contain)` — Add keyword-matching test
- `run(model_fn)` — Execute all tests
- `report(model_fn)` — Generate human-readable report

### `PromptEvaluator`
Combines static scoring + dynamic testing.

**Methods:**
- `score_static() -> PromptScoreResult` — Run scoring only
- `evaluate_dynamic(model_fn)` — Run tests only
- `full_evaluation(model_fn)` — Run both
- `report(model_fn)` — Generate comprehensive report

### `PromptOptimizer`
Suggests and applies improvements.

**Methods:**
- `optimize_suggestions(prompt)` — Get improvement tips
- `apply_basic_refactor(prompt)` — Apply structural improvements
- `generate_improved_version(prompt)` — Create enhanced version
- `compare_versions(original, improved)` — Measure improvement

## Output Examples

### Static Scoring
```
PromptScore: 72.4/100
Dimensions:
  clarity: 75.0/100 — Clarity: 45 words, 3 sentences, avg word 4.2 chars
  specificity: 68.0/100 — Specificity: 4 constraint keywords, examples=True
  structure: 80.0/100 — Structure: sections=True, role=True, task=True
  safety: 100.0/100 — Safety: 0 risk keywords detected
  measurability: 60.0/100 — Measurability: criteria=False, tests=False, validation=False
Issues:
  No explicit success criteria or metrics
Suggestions:
  Add a 'Success Criteria' section with measurable outcomes
```

### Dynamic Testing
```
Test Suite: Data Extraction
Total Tests: 3
Passed: 2 | Failed: 1 | Incomplete: 0
Pass Rate: 66.7%

Results:
  ✅ JSON Output: Expected condition met
  ✅ Topic Extraction: Expected condition met
  ❌ Sentiment Detection: Expected condition not met
```

### Full Evaluation
```
COMPREHENSIVE PROMPT EVALUATION
Prompt: Extract structured data...

STATIC ANALYSIS (Quality Dimensions)
Overall Quality Score: 72.4/100
Dimensions:
  • clarity: 75.0/100
  • specificity: 68.0/100
  • structure: 80.0/100
  • safety: 100.0/100
  • measurability: 60.0/100

DYNAMIC TESTING (Functional Validation)
Test Pass Rate: 66.7% (2/3 passed)

OVERALL SCORE: 70.5/100
```

## Workflow

### 1. Score Your Current Prompt
```python
scorer = PromptScorer()
result = scorer.score(my_prompt)
print(result.suggestions)  # Get improvement ideas
```

### 2. Add Test Cases
```python
suite = TestSuite("My Tests", my_prompt)
# Add tests for each requirement
suite.add_simple_test("Output Format", "...", should_contain=["json"])
```

### 3. Evaluate & Iterate
```python
evaluator = PromptEvaluator(my_prompt)
evaluator.add_test_suite(suite)
report = evaluator.report(model_fn)
# If pass_rate < 80%, use suggestions to improve
```

### 4. Optimize
```python
optimizer = PromptOptimizer()
suggestions = optimizer.optimize_suggestions(my_prompt)
improved = optimizer.generate_improved_version(my_prompt)
comparison = optimizer.compare_versions(my_prompt, improved)
```

## Running Examples

```bash
cd examples
python example_1_scoring.py      # Score weak vs strong prompts
python example_2_testing.py      # Run functional tests
python example_3_full_evaluation.py  # Complete workflow
```

## Design Principles

1. **No API Calls for Scoring** — Static analysis runs locally, no LLM needed
2. **Flexible Testing** — Bring your own model function
3. **Actionable Feedback** — Every score includes specific suggestions
4. **Measurable Improvement** — Compare before/after quantitatively
5. **Framework, Not Tool** — Extend with custom scoring dimensions and tests

## Contributing

This is v0.1.0. Areas for contribution:
- More sophisticated scoring heuristics (ML-based)
- Integration with popular LLM APIs
- Web UI for visual comparison
- Prompt versioning & history tracking
- Batch evaluation tools

## License

MIT
