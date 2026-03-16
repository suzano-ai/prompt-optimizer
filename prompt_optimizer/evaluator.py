"""
Unified evaluator combining scoring and testing.
"""

from .scorer import PromptScorer, PromptScoreResult
from .tester import TestSuite, PromptEvaluator as TestEvaluator
from typing import Callable, Optional


class PromptEvaluator:
    """Complete prompt evaluation combining static scoring and dynamic testing."""
    
    def __init__(self, prompt: str):
        self.prompt = prompt
        self.scorer = PromptScorer()
        self.test_suites: list[TestSuite] = []
    
    def add_test_suite(self, suite: TestSuite) -> "PromptEvaluator":
        """Add a test suite for dynamic evaluation."""
        self.test_suites.append(suite)
        return self
    
    def score_static(self) -> PromptScoreResult:
        """Run static scoring analysis."""
        return self.scorer.score(self.prompt)
    
    def evaluate_dynamic(self, model_fn: Callable[[str], str]) -> dict:
        """Run dynamic testing against a model."""
        evaluator = TestEvaluator()
        for suite in self.test_suites:
            evaluator.add_suite(suite)
        return evaluator.evaluate(model_fn)
    
    def full_evaluation(self, model_fn: Optional[Callable[[str], str]] = None) -> dict:
        """Run complete evaluation (static + dynamic if model provided)."""
        result = {
            "prompt": self.prompt[:100] + ("..." if len(self.prompt) > 100 else ""),
            "static_score": None,
            "dynamic_evaluation": None,
            "combined_score": None,
        }
        
        # Static scoring
        static = self.score_static()
        result["static_score"] = {
            "overall": static.overall,
            "dimensions": {k: v.score for k, v in static.dimensions.items()},
            "issues": static.issues,
            "suggestions": static.suggestions,
        }
        
        # Dynamic testing (if model function provided)
        if model_fn and self.test_suites:
            dynamic = self.evaluate_dynamic(model_fn)
            result["dynamic_evaluation"] = {
                "total_tests": dynamic['total_tests'],
                "passed": dynamic['total_passed'],
                "pass_rate": dynamic['overall_pass_rate'],
            }
            # Combined score: 70% static, 30% dynamic (as pass_rate)
            combined = (static.overall * 0.7) + (dynamic['overall_pass_rate'] * 100 * 0.3)
            result["combined_score"] = combined
        else:
            result["combined_score"] = static.overall
        
        return result
    
    def report(self, model_fn: Optional[Callable[[str], str]] = None) -> str:
        """Generate comprehensive evaluation report."""
        eval_result = self.full_evaluation(model_fn)
        
        lines = [
            "=" * 70,
            "COMPREHENSIVE PROMPT EVALUATION",
            "=" * 70,
            f"Prompt: {eval_result['prompt']}",
            "",
            "STATIC ANALYSIS (Quality Dimensions)",
            "-" * 70,
        ]
        
        static = eval_result["static_score"]
        lines.append(f"Overall Quality Score: {static['overall']:.1f}/100")
        lines.append("\nDimensions:")
        for dim, score in static['dimensions'].items():
            lines.append(f"  • {dim.capitalize()}: {score:.1f}/100")
        
        if static['issues']:
            lines.append("\nIssues Detected:")
            for issue in static['issues']:
                lines.append(f"  ⚠️  {issue}")
        
        if static['suggestions']:
            lines.append("\nSuggestions:")
            for suggestion in static['suggestions']:
                lines.append(f"  💡 {suggestion}")
        
        if eval_result['dynamic_evaluation']:
            lines.append("\n" + "-" * 70)
            lines.append("DYNAMIC TESTING (Functional Validation)")
            dynamic = eval_result['dynamic_evaluation']
            lines.append(f"Test Pass Rate: {dynamic['pass_rate']*100:.1f}% "
                        f"({dynamic['passed']}/{dynamic['total_tests']} passed)")
        
        lines.append("\n" + "-" * 70)
        lines.append(f"OVERALL SCORE: {eval_result['combined_score']:.1f}/100")
        lines.append("=" * 70)
        
        return "\n".join(lines)
