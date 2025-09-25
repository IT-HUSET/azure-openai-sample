#!/usr/bin/env -S deno run --allow-env --allow-read --allow-net

/**
 * Simple one-shot query tool for Azure OpenAI using Deno
 * Usage: deno run --allow-env --allow-read --allow-net ask.js "Your question here"
 * Or make it executable: chmod +x ask.js && ./ask.js "Your question here"
 */

import { AzureOpenAI } from "npm:openai@^4.0.0";
import { load } from "https://deno.land/std@0.220.1/dotenv/mod.ts";

async function main() {
  // Check for query argument
  if (Deno.args.length < 1) {
    console.error("Usage: deno run --allow-env --allow-read --allow-net ask.js \"Your question here\"");
    Deno.exit(1);
  }

  const query = Deno.args.join(" ");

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

  try {
    // Get response from Azure OpenAI with streaming
    const response = await client.chat.completions.create({
      model: deploymentName,
      messages: [{ role: "user", content: query }],
      temperature: 0.7,
      max_tokens: 1000,
      stream: true,
    });

    // Stream the response
    for await (const chunk of response) {
      if (chunk.choices?.[0]?.delta?.content) {
        await Deno.stdout.write(new TextEncoder().encode(chunk.choices[0].delta.content));
      }
    }
    console.log(); // Final newline

  } catch (error) {
    console.error(`Error: ${error}`);
    Deno.exit(1);
  }
}

// Run the main function
if (import.meta.main) {
  main();
}