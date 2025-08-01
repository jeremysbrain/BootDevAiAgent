import os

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