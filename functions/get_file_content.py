import os
from google.genai import types

MAX_CHARS = 10000
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description=f'Returns the contents of a given file, to a maximum of {MAX_CHARS} characters',
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description = "A string respresenting the name of the file, it's path is relative to the working directory",
            )
        }
    )
)

def get_file_content(working_directory, file_path):
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))

    try:
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs

    except:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(target_dir):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    try:
        with open(target_dir, 'r') as f:
            content = f.read(MAX_CHARS)
            if f.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            return content
    except Exception as e:
        return f'Error: {e}'