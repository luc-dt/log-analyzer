# Stage 1 → argparse skeleton (accept a log file path)
# Stage 2 → read the file
# Stage 3 → build the payload and POST to Ollama
# Stage 4 → stream + decode + print the response

import argparse
import requests 
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "mistral"

def read_log(path):
    with open(path, "r") as f:
        return f.read()

def analyze_log(content, question=None):
    if question:
        prompt = f"""
            You are an expert system administrator analyzing log files.
            Answer this specific question about the log: {question}
            Log content:
            {content}
        """
    else:
        prompt = f"""
            You are an expert system administrator analyzing log files.
            Analyze the following log and provide:
                1. A summary of what happened
                2. The main errors and their likely causes
                3. Recommended actions to fix the issues
            Log content:
            {content}
        """
    # Prepare the data to be sent to the Ollama API
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": True
    }

    # Send the content to Ollama API and handle streaming response
    response = requests.post(OLLAMA_URL, json=payload, stream=True)

    for line in response.iter_lines():
        if line:
            chunk = json.loads(line).get("response", "")
            print(chunk, end="", flush=True)
    
    print()

def main():
    parser = argparse.ArgumentParser(description="AI-powered log analyzer")
    parser.add_argument("--log", required=True, help="Path to the log file")
    parser.add_argument("--question", default=None, help="Custom question about the log")
    args = parser.parse_args()

    content = read_log(args.log)
    analyze_log(content, args.question)

if __name__ == "__main__":
    main()