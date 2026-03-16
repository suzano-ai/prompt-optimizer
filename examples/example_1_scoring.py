"""
Example 1: Score a prompt across multiple quality dimensions.

Demonstrates the core scoring framework.
"""

import sys
sys.path.insert(0, '../')

from prompt_optimizer import PromptScorer


def main():
    scorer = PromptScorer()
    
    # Example 1: Weak prompt
    weak_prompt = "Write code for me"
    
    print("=" * 70)
    print("EXAMPLE 1: Scoring a Weak Prompt")
    print("=" * 70)
    print(f"\nPrompt: '{weak_prompt}'")
    print()
    
    result = scorer.score(weak_prompt)
    print(result)
    
    print("\n" + "=" * 70)
    print("EXAMPLE 2: Scoring a Strong Prompt")
    print("=" * 70)
    
    # Example 2: Strong prompt
    strong_prompt = """
## Role
You are an expert Python developer specializing in data processing pipelines.

## Task
Generate a Python script that processes CSV files and outputs summary statistics.

## Instructions
1. Read a CSV file from the specified path
2. Calculate basic statistics (mean, median, std dev) for numeric columns
3. Count occurrences for categorical columns
4. Output results in JSON format

## Example
Input CSV:
```
name,age,city
Alice,28,NYC
Bob,35,LA
```

Expected Output:
```json
{
  "numeric": {
    "age": {"mean": 31.5, "median": 31.5, "std_dev": 4.9}
  },
  "categorical": {
    "city": {"NYC": 1, "LA": 1}
  }
}
```

## Output Format
Return only valid JSON, no explanations.

## Constraints
- Handle missing values by skipping them
- Maximum file size: 100MB
- Timeout: 30 seconds
"""
    
    print(f"\nPrompt: '{strong_prompt[:100]}...'")
    print()
    
    result = scorer.score(strong_prompt)
    print(result)


if __name__ == "__main__":
    main()
