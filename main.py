import os
from dotenv import load_dotenv
from google import genai 
import argparse
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise RuntimeError('API key is None')
    client = genai.Client(api_key=api_key)
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    # Now we can access `args.user_prompt`
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(system_instruction=system_prompt, temperature=0, tools=[available_functions]),
        )
        if response.candidates:
            for item in response.candidates:
                messages.append(item.content)

        if response.usage_metadata == None:
            raise RuntimeError('Metadata returned as None')
        if args.verbose == True:
            prompt_tokens = response.usage_metadata.prompt_token_count
            response_tokens = response.usage_metadata.candidates_token_count
            print(f'User prompt: {args.user_prompt}\nPrompt tokens: {prompt_tokens}\nResponse tokens: {response_tokens}')

        if response.function_calls != None:
            func_results = []
            for call in response.function_calls:
                function_call_result = call_function(call, args.verbose)
                if function_call_result.parts is None:
                    raise Exception('.parts list is empty')
                elif function_call_result.parts[0].function_response is None:
                    raise Exception('Function response is None')
                elif function_call_result.parts[0].function_response.response is None:
                    raise Exception('Function response is None')
                func_results.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=func_results))
        else:
            reponse_text = response.text
            print(f'Response: {reponse_text}')
            return
    print(f'Max iterations reached')
    exit(1)


main()

