import os
import sys
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions
from call_function import call_function
from config import MAX_ITERATIONS


load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if api_key is None:
    raise RuntimeError("No api key found.")


def main():
    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    for _ in range(MAX_ITERATIONS):
        response = client.models.generate_content(
            model='gemini-3-flash-preview',
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt
            )
        )
        if len(response.candidates) != 0:
            for candidate in response.candidates:
                messages.append(candidate.content)
        else:
            raise Exception("Error: no response candidates")

        if response.usage_metadata is None:
            raise RuntimeError("No response metadata.")

        function_responses = []
        if response.function_calls is not None:
            for function_call in response.function_calls:
                function_call_result = call_function(function_call)
                if len(function_call_result.parts) != 0:
                    if function_call_result.parts[0].function_response is not None:
                        if function_call_result.parts[0].function_response.response is not None:
                            function_responses.append(function_call_result.parts[0])
                            if args.verbose:
                                print(f"-> {function_call_result.parts[0].function_response.response}")
                        else:
                            raise Exception("Error: response is None")
                    
                    else:
                        raise Exception("Error: funciton response is None")

                else:
                    raise Exception("Error: function result parts list is empty")
        else:
            if args.verbose:
                print(f"User prompt: {args.user_prompt}")
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
            print("Response:")
            print(response.text)
            return

        messages.append(types.Content(role="user", parts=function_responses))
    print("Error: maximum number of iteration without a response reached(20)")
    sys.exit(1)


if __name__ == "__main__":
    main()
