import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_contents
from functions.write_file import schema_write_file
from functions.run_python import schema_run_python_file
from functions.call_function import call_function

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_contents,
        schema_write_file,
        schema_run_python_file,
    ]
)

def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )
    if verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)

    if response.candidates:
        for candidate in response.candidates:
            function_call_content = candidate.content
            messages.append(function_call_content)

    if not response.function_calls:
        return response.text

    function_responses = []
    for function_call_part in response.function_calls:
        function_call_result = call_function(function_call_part, verbose)
        if (
            not function_call_result.parts
            or not function_call_result.parts[0].function_response
        ):
            raise Exception("empty function call result")
        if verbose:
            print(f"-> {function_call_result.parts[0].function_response.response}")
        function_responses.append(function_call_result.parts[0])

    if not function_responses:
        raise Exception("no function responses generated, exiting.")

    messages.append(types.Content(role="tool", parts=function_responses))


if sys.argv[-1] == "--verbose":
    flag_verbose = True
else:
    flag_verbose = False

if len(sys.argv) == 1 or (flag_verbose and len(sys.argv) == 2):
    print("ERROR: No prompt provided")
    exit(1)

if flag_verbose:
    prompt = ' '.join(sys.argv[1:-1])
else:
    prompt = ' '.join(sys.argv[1:])

max_iterations = 20

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

messages = [
    types.Content(
        role="user",
        parts=[types.Part(text=prompt)]
    ),
]

iters = 0
while True:
    iters += 1
    if iters > max_iterations:
        print(f"Maximum iterations ({max_iterations}) reached.")
        sys.exit(1)

    try:
        final_response = generate_content(client, messages, flag_verbose)
        if final_response:
            print("Final response:")
            print(final_response)
            break
    except Exception as e:
        print(f"Error in generate_content: {e}")


response = client.models.generate_content(
    model='gemini-2.0-flash-001',
    contents=messages,
    config=types.GenerateContentConfig(
        tools=[available_functions], system_instruction=system_prompt
    )
)

#print(response.text)

#if response.function_calls:
#    print(f"Calling function: {response.function_calls[0].name}({response.function_calls[0].args})")
#
#if flag_verbose:
#    print("User prompt:", prompt)
#    print("Prompt tokens:", response.usage_metadata.prompt_token_count)
#    print("Response tokens:", response.usage_metadata.candidates_token_count)
#
#function_responses = []
#for function_call_part in response.function_calls:
#    function_call_result = call_function(function_call_part, flag_verbose)
#    if (
#        not function_call_result.parts
#        or not function_call_result.parts[0].function_response
#    ):
#        raise Exception("empty function call result")
#    if flag_verbose:
#        print(f"-> {function_call_result.parts[0].function_response.response}")
#    function_responses.append(function_call_result.parts[0])
#
#if not function_responses:
#    raise Exception("no function responses generated, exiting.")

