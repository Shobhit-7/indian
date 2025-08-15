from main import validate_indian_flag
import json

image_path = "wrong_flag.jpg"
result = validate_indian_flag(image_path)

print(json.dumps(result, indent=4))

with open("results_wrong.json", "w") as f:
    json.dump(result, f, indent=4)
