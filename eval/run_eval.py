import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

print("Evaluation script outline.")
print("To fully implement this, integration with the custom ChatOllama model in RAGAs is needed.")

if __name__ == "__main__":
    print("Run eval script.")
