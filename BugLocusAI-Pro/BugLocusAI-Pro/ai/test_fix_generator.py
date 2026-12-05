from ai.fix_generator import FixGenerator


generator = FixGenerator()


code = """x = 0
result = 10 / x
"""


bug = {
    "type": "Division by Zero",
    "severity": "HIGH",
    "line": 2,
    "message": "Variable 'x' contains zero and is used as a divisor."
}


result = generator.generate_fix(
    code,
    bug
)


print("\nSuccess:")
print(result["success"])


print("\nMessage:")
print(result["message"])


print("\nOriginal Code:")
print(result["original_code"])


print("\nFixed Code:")
print(result["fixed_code"])