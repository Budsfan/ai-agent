import os
from google.genai import types
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes or overwrites a file at the specified path with the provided content, relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path of the file to write to, relative to the working directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to write into the file",
            ),
        },
        required=["file_path", "content"],
    ),
)
def write_file(working_directory, file_path, content):
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))
    valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
    if valid_target_dir == False:    
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    if os.path.isdir(target_dir) is True:
        return f'Error: Cannot write to "{file_path}" as it is a directory'
    try:
        os.makedirs(working_dir_abs, exist_ok=True)
    except Exception as e:
        return f'Error: {e}'
    try:
        with open(target_dir, 'w') as f:
            try:
                f.write(content)
            except Exception as e:
                return f'Error: {e}'
    except Exception as e:
        return f'Error: {e}'
    return f'Successfully wrote to "{file_path}" {len(content)} characters written'
