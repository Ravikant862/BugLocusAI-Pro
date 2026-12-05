from ai.test_generator import TestGenerator


generator = TestGenerator()


code = """x = 0
result = 10 / x
"""


bug = {
    "type": "Division by Zero",
    "severity": "HIGH",
    "line": 2,
    "message": "Variable 'x' contains zero and is used as a divisor."
}


result = generator.generate_test(
    code,
    bug
)


print("\nSuccess:")
print(result["success"])


print("\nMessage:")
print(result["message"])


print("\nGenerated Test:")
print(result["test_code"])