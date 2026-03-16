"""
Prompt Optimizer: Multi-dimensional prompt evaluation and optimization framework.

Provides tools for scoring, testing, and iteratively improving LLM prompts.
"""

__version__ = "0.1.0"
__author__ = "Suzano"

from .evaluator import PromptEvaluator
from .scorer import PromptScorer, ScoringDimension
from .tester import PromptTest, TestSuite
from .optimizer import PromptOptimizer

__all__ = [
    "PromptEvaluator",
    "PromptScorer",
    "ScoringDimension",
    "PromptTest",
    "TestSuite",
    "PromptOptimizer",
]
