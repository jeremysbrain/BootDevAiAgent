import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes the functions or code in the specified python file using the arguments provided, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The python file to run, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="The list of arguments to provide when executing the file.",
                ),
                description="The list of arguments to provide when executing the file.",
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=[]):
    try:
        full_path = os.path.abspath(os.path.join(working_directory, file_path))
        working_abs = os.path.abspath(working_directory)
        
        if os.path.commonpath([full_path, working_abs]) != working_abs:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(full_path):
            return f'Error: File "{file_path}" not found.'
        
        if full_path[-3:] != '.py':
            return f'Error: "{file_path}" is not a Python file.'

        run_args = ['python3', full_path] + args
        #print(f'RUN: {run_args}')
        run_result = subprocess.run(args=run_args, cwd=working_abs, capture_output=True, timeout=30)
        response = []
        response.append(f'STDERR: {str(run_result.stderr, 'utf-8')}')
        if run_result.returncode != 0:
            response.append(f'Process exited with code {run_result.returncode}')
        #print(f'LENGTH: {len(run_result.stdout)}')
        if len(run_result.stdout) == 0:
            response.append('No output produced.')
        else:
            response.append(f'STDOUT: {str(run_result.stdout, 'utf-8')}')
        
        return "\n".join(response)

    except Exception as exception:
        return f"Error: executing Python file: {exception}"