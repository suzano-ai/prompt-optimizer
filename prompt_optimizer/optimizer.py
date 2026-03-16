"""
Automatic prompt optimization suggestions and iterative improvement.
"""

from .scorer import PromptScorer
from typing import Callable, Optional
import re


class PromptOptimizer:
    """Suggests and applies optimizations to improve prompts."""
    
    def __init__(self):
        self.scorer = PromptScorer()
    
    def optimize_suggestions(self, prompt: str) -> list[str]:
        """Generate optimization suggestions based on current prompt."""
        score_result = self.scorer.score(prompt)
        return score_result.suggestions
    
    def apply_basic_refactor(self, prompt: str) -> str:
        """Apply basic structural improvements."""
        refactored = prompt
        
        # Add Role section if missing
        if "you are" not in refactored.lower() and "your role" not in refactored.lower():
            refactored = "## Role\nAct as an expert assistant.\n\n" + refactored
        
        # Ensure Output Format section exists
        if "output" not in refactored.lower() and "format" not in refactored.lower():
            refactored = refactored + "\n\n## Output Format\nProvide clear, structured output."
        
        # Clean up excessive whitespace
        refactored = re.sub(r'\n{3,}', '\n\n', refactored)
        
        return refactored
    
    def suggest_examples(self, prompt: str) -> list[str]:
        """Suggest where examples could be added."""
        suggestions = []
        
        lower = prompt.lower()
        
        if "example" not in lower and "e.g." not in lower:
            # Find the task description
            if "task" in lower or "goal" in lower:
                suggestions.append(
                    "Add Examples section with 2-3 input/output pairs"
                )
        
        if "json" in lower or "output" in lower:
            if "```" not in prompt:
                suggestions.append(
                    "Include code block examples showing expected output format"
                )
        
        return suggestions
    
    def suggest_constraints(self, prompt: str) -> list[str]:
        """Suggest constraints to add specificity."""
        suggestions = []
        lower = prompt.lower()
        
        if "length" not in lower and "limit" not in lower:
            suggestions.append(
                "Specify output length constraints (e.g., '100-200 words')"
            )
        
        if "tone" not in lower and "style" not in lower:
            suggestions.append(
                "Specify desired tone/style (e.g., 'professional', 'casual')"
            )
        
        if "focus" not in lower and "emphasis" not in lower:
            suggestions.append(
                "Specify what to emphasize or prioritize in the response"
            )
        
        return suggestions
    
    def generate_improved_version(self, prompt: str, include_examples: bool = True) -> str:
        """Generate an improved version of the prompt with better structure."""
        suggestions = self.optimize_suggestions(prompt)
        
        # Start with basic refactor
        improved = self.apply_basic_refactor(prompt)
        
        # Detect and enhance structure
        lines = improved.split('\n')
        
        # Ensure clear sections
        structured_parts = {
            'role': None,
            'task': None,
            'instructions': None,
            'examples': None,
            'output_format': None,
            'constraints': None,
        }
        
        current_section = None
        for line in lines:
            lower_line = line.lower()
            if "role" in lower_line:
                current_section = 'role'
            elif "task" in lower_line:
                current_section = 'task'
            elif "instruct" in lower_line:
                current_section = 'instructions'
            elif "example" in lower_line:
                current_section = 'examples'
            elif "output" in lower_line or "format" in lower_line:
                current_section = 'output_format'
            elif "constraint" in lower_line or "limit" in lower_line:
                current_section = 'constraints'
        
        # Build improved version
        improved_lines = [
            "## Role",
            "You are an expert assistant designed to help with specific tasks.",
            "",
            "## Task",
            "Extract and process information to provide accurate, helpful responses.",
            "",
            "## Instructions",
            improved,
            "",
            "## Output Format",
            "Provide clear, structured output with proper formatting.",
            "",
            "## Constraints",
            "- Be concise and accurate",
            "- Follow all specified requirements",
            "- Provide actionable insights",
        ]
        
        return "\n".join(improved_lines)
    
    def compare_versions(self, prompt_original: str, prompt_improved: str) -> dict:
        """Compare scoring between two versions."""
        score_original = self.scorer.score(prompt_original)
        score_improved = self.scorer.score(prompt_improved)
        
        improvement_map = {}
        for dim_name in score_original.dimensions:
            orig_score = score_original.dimensions[dim_name].score
            imp_score = score_improved.dimensions[dim_name].score
            improvement_map[dim_name] = {
                'original': orig_score,
                'improved': imp_score,
                'delta': imp_score - orig_score,
            }
        
        return {
            'original_overall': score_original.overall,
            'improved_overall': score_improved.overall,
            'improvement_delta': score_improved.overall - score_original.overall,
            'dimensions': improvement_map,
        }
