"""
Prompt testing framework for validation and comparison.
"""

from dataclasses import dataclass
from typing import Callable, Optional, Any
from enum import Enum
import json


class TestStatus(Enum):
    """Test result status."""
    PASS = "pass"
    FAIL = "fail"
    INCOMPLETE = "incomplete"


@dataclass
class TestResult:
    """Individual test result."""
    name: str
    status: TestStatus
    expected: Any
    actual: Any
    message: str = ""
    
    def __repr__(self):
        status_emoji = "✅" if self.status == TestStatus.PASS else "❌" if self.status == TestStatus.FAIL else "⚠️"
        return f"{status_emoji} {self.name}: {self.message}"


class PromptTest:
    """Single test case for a prompt."""
    
    def __init__(self, name: str, input_text: str, expected_check: Callable[[str], bool], 
                 description: str = ""):
        self.name = name
        self.input_text = input_text
        self.expected_check = expected_check
        self.description = description
    
    def run(self, model_fn: Callable[[str], str]) -> TestResult:
        """Run the test with a model function."""
        try:
            output = model_fn(self.input_text)
            passed = self.expected_check(output)
            
            status = TestStatus.PASS if passed else TestStatus.FAIL
            message = f"Expected condition {'met' if passed else 'not met'}"
            
            return TestResult(
                name=self.name,
                status=status,
                expected="(check function)",
                actual=output[:100] + ("..." if len(output) > 100 else ""),
                message=message
            )
        except Exception as e:
            return TestResult(
                name=self.name,
                status=TestStatus.INCOMPLETE,
                expected="(valid output)",
                actual=str(e),
                message=f"Error during test: {str(e)[:50]}"
            )


class TestSuite:
    """Collection of tests for a prompt."""
    
    def __init__(self, name: str, prompt: str):
        self.name = name
        self.prompt = prompt
        self.tests: list[PromptTest] = []
    
    def add_test(self, test: PromptTest) -> "TestSuite":
        """Add a test to the suite."""
        self.tests.append(test)
        return self
    
    def add_simple_test(self, name: str, input_text: str, 
                       should_contain: Optional[list[str]] = None,
                       should_not_contain: Optional[list[str]] = None,
                       description: str = "") -> "TestSuite":
        """Add a simple keyword-matching test."""
        def check(output: str):
            lower_output = output.lower()
            if should_contain:
                for keyword in should_contain:
                    if keyword.lower() not in lower_output:
                        return False
            if should_not_contain:
                for keyword in should_not_contain:
                    if keyword.lower() in lower_output:
                        return False
            return True
        
        self.add_test(PromptTest(name, input_text, check, description))
        return self
    
    def run(self, model_fn: Callable[[str], str]) -> dict:
        """Run all tests and return results."""
        results = []
        passed = 0
        failed = 0
        incomplete = 0
        
        for test in self.tests:
            result = test.run(model_fn)
            results.append(result)
            
            if result.status == TestStatus.PASS:
                passed += 1
            elif result.status == TestStatus.FAIL:
                failed += 1
            else:
                incomplete += 1
        
        return {
            "suite_name": self.name,
            "prompt": self.prompt[:100] + ("..." if len(self.prompt) > 100 else ""),
            "total_tests": len(self.tests),
            "passed": passed,
            "failed": failed,
            "incomplete": incomplete,
            "pass_rate": passed / len(self.tests) if self.tests else 0,
            "results": results
        }
    
    def report(self, model_fn: Callable[[str], str]) -> str:
        """Generate a human-readable test report."""
        results_dict = self.run(model_fn)
        
        report_lines = [
            f"Test Suite: {results_dict['suite_name']}",
            f"Total Tests: {results_dict['total_tests']}",
            f"Passed: {results_dict['passed']} | Failed: {results_dict['failed']} | Incomplete: {results_dict['incomplete']}",
            f"Pass Rate: {results_dict['pass_rate']*100:.1f}%",
            "",
            "Results:",
        ]
        
        for result in results_dict['results']:
            report_lines.append(f"  {result}")
        
        return "\n".join(report_lines)


class PromptEvaluator:
    """Evaluates a prompt against multiple test suites."""
    
    def __init__(self):
        self.suites: list[TestSuite] = []
    
    def add_suite(self, suite: TestSuite) -> "PromptEvaluator":
        """Add a test suite."""
        self.suites.append(suite)
        return self
    
    def evaluate(self, model_fn: Callable[[str], str]) -> dict:
        """Evaluate the prompt against all suites."""
        all_results = []
        total_passed = 0
        total_tests = 0
        
        for suite in self.suites:
            result = suite.run(model_fn)
            all_results.append(result)
            total_passed += result['passed']
            total_tests += result['total_tests']
        
        return {
            "total_suites": len(self.suites),
            "total_tests": total_tests,
            "total_passed": total_passed,
            "overall_pass_rate": total_passed / total_tests if total_tests > 0 else 0,
            "suite_results": all_results
        }
    
    def report(self, model_fn: Callable[[str], str]) -> str:
        """Generate comprehensive evaluation report."""
        eval_result = self.evaluate(model_fn)
        
        report_lines = [
            "=" * 60,
            "PROMPT EVALUATION REPORT",
            "=" * 60,
            f"Total Suites: {eval_result['total_suites']}",
            f"Total Tests: {eval_result['total_tests']}",
            f"Passed: {eval_result['total_passed']}",
            f"Overall Pass Rate: {eval_result['overall_pass_rate']*100:.1f}%",
            "",
        ]
        
        for suite_result in eval_result['suite_results']:
            report_lines.append(f"\n### {suite_result['suite_name']}")
            report_lines.append(f"Tests: {suite_result['total_tests']} | "
                              f"Passed: {suite_result['passed']} | "
                              f"Failed: {suite_result['failed']} | "
                              f"Pass Rate: {suite_result['pass_rate']*100:.1f}%")
            for result in suite_result['results']:
                report_lines.append(f"  {result}")
        
        report_lines.append("\n" + "=" * 60)
        return "\n".join(report_lines)
