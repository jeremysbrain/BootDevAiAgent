import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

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

messages = [
    types.Content(
        role="user",
        parts=[types.Part(text=prompt)]
    ),
]

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

response = client.models.generate_content(
    model='gemini-2.0-flash-001', contents=messages
)
print(response.text)
if flag_verbose:
    print("User prompt:", prompt)
    print("Prompt tokens:", response.usage_metadata.prompt_token_count)
    print("Response tokens:", response.usage_metadata.candidates_token_count)