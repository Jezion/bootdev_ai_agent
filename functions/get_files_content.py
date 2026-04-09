import os
from google.genai import types

MAX_CHARS = 10000

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description=f"Reads file content. If content is too big it will be truncated to {MAX_CHARS} chars",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to file, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

def get_file_content(working_directory, file_path):
    try:
        wkda = os.path.abspath(working_directory)
        full_path = os.path.normpath(os.path.join(wkda, file_path))
        if os.path.commonpath([full_path, wkda]) != wkda:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(full_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        content = ""
        with open(full_path, "r") as file:
            content = file.read(MAX_CHARS)
            if file.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]' 
        return content
    except Exception as ex:
        return f'Error: "{ex}"'
