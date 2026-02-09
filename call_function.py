from google.genai import types
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.run_python_file import schema_run_python_file, run_python_file
from functions.write_file import schema_write_file, write_file

available_functions = types.Tool(
    function_declarations=(schema_get_files_info,schema_get_file_content,schema_run_python_file,schema_write_file),
)

def call_function(function_call, verbose=False):
    if verbose:
        print(f"Calling function: {function_call.name}({function_call.args})")
    else:
        print(f" - Calling function: {function_call.name}")
    function_map={
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file,
    }
    called_func = function_call.name or ''
    if called_func not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=called_func,
                    response={"error": f"Unknown function: {called_func}"},
                )
            ]
        )
    args = dict(function_call.args or {})
    args["working_directory"] = "./calculator"
    function_result = function_map[called_func](**args)
    return types.Content(
    role="tool",
    parts=[
        types.Part.from_function_response(
            name=called_func,
            response={"result": function_result},
        )
    ],
)