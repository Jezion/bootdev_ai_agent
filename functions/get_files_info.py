import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["directory"],
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

def get_files_info(working_directory, directory):
    try:
        header = f"Result for {directory} directory:"
        wda = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(wda, directory))
        valid_target_dir = os.path.commonpath([wda, target_dir]) == wda
        if not valid_target_dir:
            return f'{header}\n    Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_dir):
            return f'{header}\n    Error: "{directory}" is not a directory'
        item_list = [header]
        for item in os.listdir(target_dir):
            item_path = os.path.join(target_dir, item)
            item_list.append(f"  - {item}: file_size={os.path.getsize(item_path)}, is_dir={os.path.isdir(item_path)}")
        return '\n'.join(item_list)
    except Exception as ex:
        return f'Error: {ex}'
