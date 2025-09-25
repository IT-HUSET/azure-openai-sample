#!/usr/bin/env python3
# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "openai>=1.0",
#     "python-dotenv>=1.0",
# ]
# ///

import os
import sys
from dotenv import load_dotenv
from openai import AzureOpenAI

def main():
    # Load environment variables
    load_dotenv()

    # Get Azure OpenAI credentials
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    azure_endpoint = os.getenv("AZURE_OPENAI_BASE_URL")

    if not api_key or not azure_endpoint:
        print("Error: Missing Azure OpenAI credentials in .env file")
        sys.exit(1)

    # Initialize Azure OpenAI client
    client = AzureOpenAI(
        api_key=api_key,
        api_version="2024-08-01-preview",  # Latest stable API version
        azure_endpoint=azure_endpoint
    )

    # Get deployment name from user or use default
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT")

    if not deployment_name:
        print("\n⚠️  No deployment name found in .env file!")
        print("\nTo find your deployment name:")
        print("1. Go to https://portal.azure.com")
        print("2. Navigate to your Azure OpenAI resource")
        print("3. Click on 'Model deployments' or 'Deployments'")
        print("4. Copy the 'Deployment name' (not the model name)")
        print("5. Add it to your .env file as AZURE_OPENAI_DEPLOYMENT=your-deployment-name")
        print("\nCommon deployment names: gpt-35-turbo, gpt-4, gpt-4-turbo, gpt-4o")
        print("\nEnter your deployment name: ", end="")
        deployment_name = input().strip()
        if not deployment_name:
            print("No deployment name provided. Exiting.")
            sys.exit(1)

    print(f"\nAzure OpenAI Chat (using deployment: {deployment_name})")
    print("Type 'quit' or 'exit' to end the conversation")
    print("-" * 50)

    # Main conversation loop
    messages = []

    while True:
        # Get user input
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if user_input.lower() in ['quit', 'exit']:
            print("Goodbye!")
            break

        if not user_input:
            continue

        # Add user message to conversation
        messages.append({"role": "user", "content": user_input})

        try:
            # Get response from Azure OpenAI
            print("\nAI: ", end="", flush=True)

            response = client.chat.completions.create(
                model=deployment_name,
                messages=messages,
                temperature=0.7,
                max_tokens=1000,
                stream=True  # Enable streaming for better UX
            )

            # Stream and collect the response
            full_response = ""
            for chunk in response:
                if chunk.choices and len(chunk.choices) > 0:
                    if chunk.choices[0].delta and chunk.choices[0].delta.content:
                        content = chunk.choices[0].delta.content
                        print(content, end="", flush=True)
                        full_response += content

            print()  # New line after response

            # Add assistant response to conversation history
            messages.append({"role": "assistant", "content": full_response})

        except Exception as e:
            print(f"\nError: {e}")
            if "DeploymentNotFound" in str(e):
                print("\n⚠️  The deployment name is incorrect!")
                print("Please check your Azure OpenAI resource for the correct deployment name.")
                print("Update AZURE_OPENAI_DEPLOYMENT in your .env file.")
                break
            else:
                print("Note: Check your Azure OpenAI configuration.")

if __name__ == "__main__":
    main()