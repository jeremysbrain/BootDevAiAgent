import os
from google.genai import types

schema_get_file_contents = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and prints the contents of a file.  If a file has more than 10000 characters the output is truncated",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file to read, relative to the working directory",
            ),
        },
    ),
)

def get_file_content(working_directory, file_path):
    try:
        full_path = os.path.abspath(os.path.join(working_directory, file_path))
        working_abs = os.path.abspath(working_directory)
        MAX_CHARS = 10000
        
        if os.path.commonpath([full_path, working_abs]) != working_abs:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(full_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        
        truncate_message = f'[...File "{file_path}" truncated at 10000 characters]'

        with open(full_path, "r") as file:
            file_contents = file.read()
            if len(file_contents) > MAX_CHARS:
                file_contents = file_contents[:MAX_CHARS] + truncate_message
        return file_contents
        
    except Exception as exception:
        return f"Error: {exception}"