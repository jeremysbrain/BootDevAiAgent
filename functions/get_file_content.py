import os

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