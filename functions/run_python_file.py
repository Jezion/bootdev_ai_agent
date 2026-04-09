import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description=f"Run python scripts(files with .py extension). The scripts may take arguments.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path", "args"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to python file, relative to the working directory (default is the working directory itself)",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="List of arguments that will be passed to the python script",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    wda = os.path.abspath(working_directory)
    normal_file_path = os.path.normpath(os.path.join(wda, file_path))
    if os.path.commonpath([wda, normal_file_path]) != wda:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(normal_file_path):
        return f'Error "{file_path}" does not exist or is not a regular file'
    if not normal_file_path.endswith('.py'):
        return f'Error "{file_path}" is not a Python file'

    command = ["python", normal_file_path]
    if args:
        command.extend(args)

    try:
        cp = subprocess.run(command, cwd=wda, capture_output=True)
        result = f"Process exited with code {cp.returncode}"
        if cp.stderr or cp.stdout:
            if cp.stdout:
                result = f"{result} STDOUT: {cp.stdout}"
            if cp.stderr:
                result = f"{result} STDERR: {cp.stderr}"
        else:
            result = f"{result} No output produced"
        return result
    except Exception as ex:
        return f"Error: executing Python file: {ex}"
