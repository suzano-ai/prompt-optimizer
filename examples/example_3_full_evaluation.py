"""
Example 3: Complete evaluation combining static scoring and dynamic testing.

Demonstrates integrated quality assessment workflow.
"""

import sys
sys.path.insert(0, '../')

from prompt_optimizer import PromptEvaluator, TestSuite


def mock_llm_json_parser(user_input: str) -> str:
    """Mock LLM that attempts to parse and structure responses."""
    return '{"extracted": "true", "confidence": 0.88}'


def main():
    # Define a data extraction prompt
    extraction_prompt = """
Extract structured data from unstructured text.
Parse dates, emails, and entities.
Output as JSON.
"""
    
    print("=" * 70)
    print("EXAMPLE 3: Complete Prompt Evaluation")
    print("=" * 70)
    print(f"\nPrompt: {extraction_prompt}\n")
    
    # Create evaluator
    evaluator = PromptEvaluator(extraction_prompt)
    
    # Add test suite
    suite = TestSuite("Data Extraction Tests", extraction_prompt)
    suite.add_simple_test(
        "JSON Valid Format",
        "Extract from: John@example.com on 2024-01-15",
        should_contain=["json", "email", "date"],
    )
    suite.add_simple_test(
        "Entity Recognition",
        "Find entities in: Apple CEO Tim Cook",
        should_contain=["apple", "tim"],
    )
    
    evaluator.add_test_suite(suite)
    
    # Run complete evaluation
    print("Running complete evaluation...\n")
    report = evaluator.report(mock_llm_json_parser)
    print(report)


if __name__ == "__main__":
    main()
