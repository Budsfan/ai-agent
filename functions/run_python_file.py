import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name='run_python_file',
    description='executes a python file from within a working directory',
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description='The name of a python file within the working directory.',
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description='An array passed through containing any arguments required for the program.  The contents of the array are strings.  run_python_file automatically adds those to the commands list',
                items=types.Schema(
                    type=types.Type.STRING,
                    description='A string representing one of the arguments provided.',
                ),
            ),
        },
        required=['file_path'],
    )
)


def run_python_file(working_directory, file_path, args=None):
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path)) 
    valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
    if valid_target_dir == False:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if os.path.isfile(target_dir) is False:
        return f'Error: "{file_path}" does not exist or is not a regular file'
    if file_path.endswith('.py') == False:
        return f'Error: "{file_path}" is not a Python file'
    try:
        command = ["python", target_dir]
        if args!= None:
            command.extend(args)
        result = subprocess.run(command, capture_output=True, text=True, timeout=30)
        output_str = ''
        if result.returncode != 0:
            output_str += f'Process exited with code {result.returncode}\n'
        if result.stderr == None and result.stdout == None:
            output_str += f'No output produced\n'
        if result.stdout != None:
            output_str += f'STDOUT: {result.stdout}\n'
        if result.stderr != None:
            output_str += f'STDERR: {result.stderr}\n'
        return output_str
    except Exception as e:
        return f'Error: {e}'

