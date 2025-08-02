import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    try:
        full_path = os.path.abspath(os.path.join(working_directory, directory))
        working_abs = os.path.abspath(working_directory)

        if os.path.commonpath([full_path, working_abs]) != working_abs:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        if not os.path.isdir(full_path):
            return f'Error: "{directory}" is not a directory'
        
        dir_contents = os.listdir(full_path)
        file_list = []

        for dir_item in dir_contents:
            item_path = os.path.join(full_path, dir_item)
            is_dir = os.path.isdir(item_path)
            item_size = os.path.getsize(item_path)
            file_list.append(f"- {dir_item}: file_size={item_size} bytes, is_dir={is_dir}")
        return "\n".join(file_list)
    except Exception as exception:
        return f"Error: {exception}"