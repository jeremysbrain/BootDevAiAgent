import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_contents
from functions.write_file import schema_write_file
from functions.run_python import schema_run_python_file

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

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_contents,
        schema_write_file,
        schema_run_python_file,
    ]
)
response = client.models.generate_content(
    model='gemini-2.0-flash-001',
    contents=messages,
    config=types.GenerateContentConfig(
        tools=[available_functions], system_instruction=system_prompt
    )
)

print(response.text)

if response.function_calls:
    print(f"Calling function: {response.function_calls[0].name}({response.function_calls[0].args})")

if flag_verbose:
    print("User prompt:", prompt)
    print("Prompt tokens:", response.usage_metadata.prompt_token_count)
    print("Response tokens:", response.usage_metadata.candidates_token_count)