import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function


def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    client = genai.Client(api_key=api_key)
    count = 20
    debug_txt = []
    for _ in range(count):
        count -= 1
        msg = client.models.generate_content(model="gemini-2.5-flash", contents=messages, config=types.GenerateContentConfig(tools=available_functions, system_instruction=system_prompt))
        if msg.usage_metadata is None:
            raise RuntimeError(f"API call failed {msg.text}")
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {msg.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {msg.usage_metadata.candidates_token_count}")
        debug_txt.append(msg.text)
        if msg.candidates:
            for candidate in msg.candidates:
                if candidate.content:
                    messages.append(candidate.content)
        if msg.function_calls:
            func_results = []
            for fc in msg.function_calls:
                function_call_result = call_function(fc, args.verbose)
                if not function_call_result.parts or not function_call_result.parts[0].function_response or not function_call_result.parts[0].function_response.response:
                    raise Exception("Error when calling funct")
                func_results.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=func_results))
        else:
            print(msg.text)
            break

    if count <= 0:
        print("Reached max iteration")

if __name__ == "__main__":
    main()
