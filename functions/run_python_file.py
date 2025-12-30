import os
import subprocess
from google.genai import types


def run_python_file(working_directory, file_path, args=None):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        abs_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))
        if os.path.commonpath([abs_working_dir, abs_file_path]) != abs_working_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(abs_file_path) or os.path.isdir(abs_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        command = ["python", abs_file_path]
        if args is not None:
            command.extend(args)
        completed_process = subprocess.run(command, cwd=abs_working_dir, capture_output=True, timeout=30, text=True)
        output_str = ""
        if completed_process.returncode != 0:
             output_str += f"Process exited with code {completed_process.returncode}\n"
        if len(completed_process.stdout) == 0 and len(completed_process.stderr) == 0:
            output_str += f"No output produced\n"
        else:
            output_str += f"STDOUT: {completed_process.stdout}\n"
            output_str += f"STDERR: {completed_process.stderr}\n"
        return output_str

    except Exception as e:
        return f"Error: executing Python file: {e}"


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute files with optional arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to the python file to execute from, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Arguments to pass to the python file to execute, this are optional."
            )
        },
        required=["file_path"],
    ),
)
