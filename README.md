# Indian Flag Validator

This project automatically validates images of the Indian flag according to official standards.

## Features
- Checks aspect ratio (3:2)
- Validates stripe colors (saffron, white, green)
- Checks stripe proportions (1/3 height each)
- Detects Ashoka Chakra position
- Validates 24 spokes of the Ashoka Chakra
- Provides detailed JSON output

## How to Run
1. Install dependencies:
   pip install -r requirements.txt
2. Place your flag image in the folder (e.g., test_flag.jpg)
3. Run the program:
   python run.py

## Output
- JSON format with detailed validation results.
- Results are also saved in results.json

## Author
Made by Shobhit Shukla
