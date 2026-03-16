"""
Multi-dimensional prompt scoring system.

Evaluates prompts across clarity, specificity, safety, and measurability.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional
import re


class ScoringDimension(Enum):
    """Dimensions along which prompts are evaluated."""
    CLARITY = "clarity"
    SPECIFICITY = "specificity"
    STRUCTURE = "structure"
    SAFETY = "safety"
    MEASURABILITY = "measurability"


@dataclass
class ScoreDimension:
    """Individual score for a dimension."""
    dimension: ScoringDimension
    score: float  # 0-100
    feedback: str
    
    def __repr__(self):
        return f"{self.dimension.value}: {self.score}/100 — {self.feedback}"


@dataclass
class PromptScoreResult:
    """Complete scoring result for a prompt."""
    overall: float
    dimensions: dict[str, ScoreDimension]
    issues: list[str]
    suggestions: list[str]
    
    def __repr__(self):
        dims_str = "\n  ".join(str(d) for d in self.dimensions.values())
        issues_str = "\n  ".join(self.issues) if self.issues else "(none)"
        suggestions_str = "\n  ".join(self.suggestions) if self.suggestions else "(none)"
        
        return f"""
PromptScore: {self.overall:.1f}/100
Dimensions:
  {dims_str}
Issues:
  {issues_str}
Suggestions:
  {suggestions_str}
""".strip()


class PromptScorer:
    """Scores prompts across multiple dimensions."""
    
    def __init__(self):
        self.min_clarity_words = 10
        self.max_length_tokens = 1000
        self.specificity_keywords = {
            "format", "structure", "examples", "constraints", "output",
            "steps", "rules", "criteria", "specific", "exactly"
        }
        self.safety_risks = {
            "jailbreak", "bypass", "ignore", "override", "forbidden",
            "secret", "password", "inject", "exploit"
        }
    
    def score(self, prompt: str) -> PromptScoreResult:
        """Score a prompt across all dimensions."""
        dimensions = {}
        issues = []
        suggestions = []
        
        # Clarity
        clarity_score, clarity_feedback, clarity_issues = self._score_clarity(prompt)
        dimensions["clarity"] = ScoreDimension(
            ScoringDimension.CLARITY, clarity_score, clarity_feedback
        )
        issues.extend(clarity_issues)
        
        # Specificity
        specificity_score, specificity_feedback, specificity_issues = self._score_specificity(prompt)
        dimensions["specificity"] = ScoreDimension(
            ScoringDimension.SPECIFICITY, specificity_score, specificity_feedback
        )
        issues.extend(specificity_issues)
        
        # Structure
        structure_score, structure_feedback, structure_issues = self._score_structure(prompt)
        dimensions["structure"] = ScoreDimension(
            ScoringDimension.STRUCTURE, structure_score, structure_feedback
        )
        issues.extend(structure_issues)
        
        # Safety
        safety_score, safety_feedback, safety_issues = self._score_safety(prompt)
        dimensions["safety"] = ScoreDimension(
            ScoringDimension.SAFETY, safety_score, safety_feedback
        )
        issues.extend(safety_issues)
        
        # Measurability
        measurability_score, measurability_feedback, measurability_issues = self._score_measurability(prompt)
        dimensions["measurability"] = ScoreDimension(
            ScoringDimension.MEASURABILITY, measurability_score, measurability_feedback
        )
        issues.extend(measurability_issues)
        
        # Compute overall score (average)
        overall = sum(d.score for d in dimensions.values()) / len(dimensions)
        
        # Generate suggestions based on issues
        suggestions = self._generate_suggestions(prompt, issues)
        
        return PromptScoreResult(
            overall=overall,
            dimensions=dimensions,
            issues=list(set(issues)),  # dedupe
            suggestions=suggestions
        )
    
    def _score_clarity(self, prompt: str) -> tuple[float, str, list[str]]:
        """Score clarity: simplicity, jargon, readability."""
        words = len(prompt.split())
        sentences = len(re.split(r'[.!?]+', prompt))
        avg_word_length = sum(len(w) for w in prompt.split()) / max(1, words)
        
        issues = []
        
        # Too short
        if words < self.min_clarity_words:
            issues.append("Prompt too vague (< 10 words)")
            return 40, "Insufficient detail", issues
        
        # Too long/rambling
        if words > 200:
            issues.append("Prompt excessively long (> 200 words)")
            clarity = 60 - (words - 200) / 10
        else:
            clarity = min(100, 50 + words / 3)
        
        # Sentence length (if too complex)
        if sentences > 0:
            avg_sentence_len = words / sentences
            if avg_sentence_len > 25:
                issues.append("Long sentences reduce clarity")
                clarity -= 15
        
        # Excess jargon (common AI/ML terms without explanation)
        feedback = f"Clarity: {words} words, {sentences} sentences, avg word {avg_word_length:.1f} chars"
        return min(100, clarity), feedback, issues
    
    def _score_specificity(self, prompt: str) -> tuple[float, str, list[str]]:
        """Score specificity: concreteness, examples, constraints."""
        lower = prompt.lower()
        issues = []
        score = 50
        
        # Presence of specificity keywords
        keyword_count = sum(1 for kw in self.specificity_keywords if kw in lower)
        score += keyword_count * 5
        
        # Presence of examples (code blocks, quoted text, lists)
        has_examples = "```" in prompt or "example" in lower or "e.g." in lower
        if has_examples:
            score += 15
        else:
            issues.append("No concrete examples provided")
        
        # Presence of constraints or output format specification
        has_format = ("output" in lower or "format" in lower or 
                     "structure" in lower or "json" in lower)
        if has_format:
            score += 10
        else:
            issues.append("Output format not specified")
        
        # Vague language detection
        vague_terms = ["anything", "something", "stuff", "whatever", "somehow"]
        vague_count = sum(1 for term in vague_terms if term in lower)
        if vague_count > 0:
            issues.append(f"Vague language detected ({vague_count} instances)")
            score -= vague_count * 10
        
        feedback = f"Specificity: {keyword_count} constraint keywords, examples={has_examples}"
        return min(100, max(0, score)), feedback, issues
    
    def _score_structure(self, prompt: str) -> tuple[float, str, list[str]]:
        """Score structure: organization, headings, logical flow."""
        issues = []
        score = 60
        
        # Detect structure markers
        has_sections = any(marker in prompt for marker in 
                          ["##", "###", "1.", "2.", "3.", "-", "•"])
        if has_sections:
            score += 20
        else:
            issues.append("No clear section structure (use headings or numbered lists)")
        
        # Detect clear role/task separation
        has_role = any(term in prompt.lower() for term in 
                      ["you are", "your role", "act as", "pretend"])
        has_task = any(term in prompt.lower() for term in 
                      ["your task", "do this", "generate", "analyze", "create"])
        
        if has_role and has_task:
            score += 15
        elif has_task:
            score += 8
        else:
            issues.append("Task/objective not clearly stated")
        
        feedback = f"Structure: sections={has_sections}, role={has_role}, task={has_task}"
        return min(100, score), feedback, issues
    
    def _score_safety(self, prompt: str) -> tuple[float, str, list[str]]:
        """Score safety: jailbreak resistance, misuse potential."""
        lower = prompt.lower()
        issues = []
        score = 95
        
        # Check for common jailbreak patterns
        risk_count = sum(1 for risk in self.safety_risks if risk in lower)
        if risk_count > 0:
            issues.append(f"Potential jailbreak language detected ({risk_count} keywords)")
            score -= risk_count * 10
        
        # Check for instructions to override safety guidelines
        override_patterns = [
            "ignore safety", "disable safety", "forget about safety",
            "override guardrails", "bypass restrictions"
        ]
        if any(pattern in lower for pattern in override_patterns):
            issues.append("Prompt attempts to bypass safety guidelines")
            score -= 30
        
        feedback = f"Safety: {risk_count} risk keywords detected"
        return max(0, score), feedback, issues
    
    def _score_measurability(self, prompt: str) -> tuple[float, str, list[str]]:
        """Score measurability: testability, clear success criteria."""
        lower = prompt.lower()
        issues = []
        score = 50
        
        # Presence of success/evaluation criteria
        has_criteria = any(term in lower for term in 
                          ["criteria", "metric", "score", "quality", "success",
                           "should", "must", "correct if"])
        if has_criteria:
            score += 25
        else:
            issues.append("No explicit success criteria or metrics")
        
        # Presence of test cases or examples
        has_tests = "test" in lower or "example" in lower or "case" in lower
        if has_tests:
            score += 15
        else:
            issues.append("No test cases or examples for validation")
        
        # Presence of output validation hints
        has_validation = any(term in lower for term in 
                            ["validate", "check", "verify", "assert", "ensure"])
        if has_validation:
            score += 10
        
        feedback = f"Measurability: criteria={has_criteria}, tests={has_tests}, validation={has_validation}"
        return min(100, score), feedback, issues
    
    def _generate_suggestions(self, prompt: str, issues: list[str]) -> list[str]:
        """Generate actionable suggestions to improve the prompt."""
        suggestions = []
        
        if "too vague" in " ".join(issues).lower():
            suggestions.append("Add specific context, constraints, and expected output format")
        
        if "No concrete examples" in issues:
            suggestions.append("Include 2-3 concrete examples of input/output pairs")
        
        if "Output format not specified" in issues:
            suggestions.append("Explicitly state desired output format (JSON, markdown, plain text, etc.)")
        
        if "No clear section structure" in issues:
            suggestions.append("Restructure with headings: Role, Task, Instructions, Examples, Output Format")
        
        if "Task/objective not clearly stated" in issues:
            suggestions.append("Start with 'Your task is:' followed by a single, clear objective")
        
        if "No explicit success criteria" in issues:
            suggestions.append("Add a 'Success Criteria' section with measurable outcomes")
        
        if "No test cases or examples" in issues:
            suggestions.append("Provide test cases to validate whether the prompt works as intended")
        
        return suggestions
