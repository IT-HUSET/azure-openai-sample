#!/usr/bin/env -S deno run --allow-env --allow-read --allow-net

/**
 * Interactive chat with Azure OpenAI using Deno
 * Usage: deno run --allow-env --allow-read --allow-net chat.js
 * Or make it executable: chmod +x chat.js && ./chat.js
 */

import { AzureOpenAI } from "npm:openai@^4.0.0";
import { load } from "https://deno.land/std@0.220.1/dotenv/mod.ts";

async function main() {
  // Load environment variables from parent directory's .env
  await load({ envPath: "../.env", export: true });

  // Get Azure OpenAI credentials
  const apiKey = Deno.env.get("AZURE_OPENAI_API_KEY");
  const azureEndpoint = Deno.env.get("AZURE_OPENAI_BASE_URL");
  const deploymentName = Deno.env.get("AZURE_OPENAI_DEPLOYMENT") || "gpt-5";

  if (!apiKey || !azureEndpoint) {
    console.error("Error: Missing Azure OpenAI credentials in .env file");
    Deno.exit(1);
  }

  // Initialize Azure OpenAI client
  const client = new AzureOpenAI({
    apiKey,
    apiVersion: "2024-08-01-preview",
    endpoint: azureEndpoint,
  });

  console.log(`Azure OpenAI Chat (using deployment: ${deploymentName})`);
  console.log("Type 'quit' or 'exit' to end the conversation");
  console.log("-".repeat(50));

  // Conversation history
  const messages = [];

  // Setup text encoder/decoder for stdin
  const encoder = new TextEncoder();
  const decoder = new TextDecoder();

  while (true) {
    // Prompt for user input
    await Deno.stdout.write(encoder.encode("\nYou: "));

    // Read user input
    const buf = new Uint8Array(1024);
    const n = await Deno.stdin.read(buf);

    if (n === null) {
      console.log("\nGoodbye!");
      break;
    }

    const userInput = decoder.decode(buf.subarray(0, n)).trim();

    if (userInput.toLowerCase() === "quit" || userInput.toLowerCase() === "exit") {
      console.log("Goodbye!");
      break;
    }

    if (!userInput) {
      continue;
    }

    // Add user message to conversation
    messages.push({ role: "user", content: userInput });

    try {
      // Get response from Azure OpenAI
      await Deno.stdout.write(encoder.encode("\nAI: "));

      const response = await client.chat.completions.create({
        model: deploymentName,
        messages,
        temperature: 0.7,
        max_tokens: 1000,
        stream: true,
      });

      // Stream and collect the response
      let fullResponse = "";
      for await (const chunk of response) {
        if (chunk.choices?.[0]?.delta?.content) {
          const content = chunk.choices[0].delta.content;
          await Deno.stdout.write(encoder.encode(content));
          fullResponse += content;
        }
      }

      console.log(); // New line after response

      // Add assistant response to conversation history
      messages.push({ role: "assistant", content: fullResponse });

    } catch (error) {
      console.error(`\nError: ${error}`);
      if (String(error).includes("DeploymentNotFound")) {
        console.error("Check your deployment name in .env file");
        break;
      }
    }
  }
}

// Run the main function
if (import.meta.main) {
  main();
}