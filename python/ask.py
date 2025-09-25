#!/usr/bin/env python3
# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "openai>=1.0",
#     "python-dotenv>=1.0",
# ]
# ///

"""
Simple one-shot query tool for Azure OpenAI.
Usage: uvx ask.py "Your question here"
"""

import os
import sys
from dotenv import load_dotenv
from openai import AzureOpenAI

def main():
    # Check for query argument
    if len(sys.argv) < 2:
        print("Usage: uvx ask.py \"Your question here\"")
        sys.exit(1)

    query = " ".join(sys.argv[1:])

    # Load environment variables
    load_dotenv()

    # Get Azure OpenAI credentials
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    azure_endpoint = os.getenv("AZURE_OPENAI_BASE_URL")
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-mini")

    if not api_key or not azure_endpoint:
        print("Error: Missing Azure OpenAI credentials in .env file")
        sys.exit(1)

    # Initialize Azure OpenAI client
    client = AzureOpenAI(
        api_key=api_key,
        api_version="2024-08-01-preview",
        azure_endpoint=azure_endpoint
    )

    try:
        # Get response from Azure OpenAI
        response = client.chat.completions.create(
            model=deployment_name,
            messages=[{"role": "user", "content": query}],
            temperature=0.7,
            max_tokens=1000,
            stream=True
        )

        # Stream the response
        for chunk in response:
            if chunk.choices and len(chunk.choices) > 0:
                if chunk.choices[0].delta and chunk.choices[0].delta.content:
                    print(chunk.choices[0].delta.content, end="", flush=True)
        print()  # Final newline

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()