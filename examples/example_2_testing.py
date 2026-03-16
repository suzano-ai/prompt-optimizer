"""
Example 2: Test a prompt using dynamic test suites.

Demonstrates functional validation of prompts.
"""

import sys
sys.path.insert(0, '../')

from prompt_optimizer import PromptTest, TestSuite


def mock_model(prompt_input: str) -> str:
    """
    Mock LLM that responds based on input pattern.
    In real usage, this would call your actual model API.
    """
    input_lower = input_prompt.lower()
    
    if "json format" in input_lower:
        return '{"response": "Extracted in JSON", "confidence": 0.95}'
    elif "list" in input_lower:
        return "1. First item\n2. Second item\n3. Third item"
    elif "explain" in input_lower:
        return "This is a detailed explanation with technical depth."
    else:
        return "Generated response"


def main():
    # Define the prompt we're testing
    test_prompt = """
## Task
Analyze the given text and extract key information.

## Output Format
Return results as JSON with 'topics' and 'sentiment' keys.

## Examples
Input: "I love this new API"
Output: {"topics": ["API"], "sentiment": "positive"}
"""
    
    print("=" * 70)
    print("EXAMPLE 2: Testing Prompt Functionality")
    print("=" * 70)
    print(f"\nPrompt: {test_prompt[:100]}...\n")
    
    # Create test suite
    suite = TestSuite("Text Analysis Prompt Tests", test_prompt)
    
    # Add simple keyword-matching tests
    suite.add_simple_test(
        name="JSON Output Format",
        input_text="Analyze: I love this new API",
        should_contain=["json", "topics", "sentiment"],
        description="Checks if response follows JSON format"
    )
    
    suite.add_simple_test(
        name="Topic Extraction",
        input_text="Extract topics from: Machine learning is powerful",
        should_contain=["machine", "learning"],
        should_not_contain=["error", "failed"],
        description="Validates topic extraction"
    )
    
    suite.add_simple_test(
        name="Sentiment Detection",
        input_text="This is terrible and I hate it",
        should_contain=["negative"],
        description="Checks sentiment analysis"
    )
    
    # Run tests
    print("Running test suite...\n")
    results = suite.run(mock_model)
    
    print(f"Results Summary:")
    print(f"  Total: {results['total_tests']}")
    print(f"  Passed: {results['passed']}")
    print(f"  Failed: {results['failed']}")
    print(f"  Incomplete: {results['incomplete']}")
    print(f"  Pass Rate: {results['pass_rate']*100:.1f}%")
    print("\nDetailed Results:")
    for result in results['results']:
        print(f"  {result}")


if __name__ == "__main__":
    main()
