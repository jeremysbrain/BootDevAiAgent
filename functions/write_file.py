import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes a string of text to the specified file.  If the file exists it will overwrite any contents in the file.  This function is constrained to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path relative to the working directory to open and write text to.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The text to write to the file specified in file_path",
            ),
        },
    ),
)

def write_file(working_directory, file_path, content):
    try:
        full_path = os.path.abspath(os.path.join(working_directory, file_path))
        working_abs = os.path.abspath(working_directory)

        if os.path.commonpath([full_path, working_abs]) != working_abs:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        
        with open(full_path, "w") as file:
            file.write(content)
            file.close()
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as exception:
        return f"Error: {exception}"