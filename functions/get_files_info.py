import os
from google.genai import types


def get_files_info(working_directory, directory="."):
    try:
        abs_working_directory = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(abs_working_directory, directory))
        valid_target_dir = os.path.commonpath([abs_working_directory, target_dir]) == abs_working_directory
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'
        dir_list = os.listdir(target_dir)
        dir_string = ""
        for el in dir_list:
            dir_string += "- "
            dir_string += el + ": "
            file_size = str(os.path.getsize(target_dir + "/" + el))
            dir_string += "file_size=" + file_size + ", "
            is_dir = str(os.path.isdir(target_dir + "/" + el))
            dir_string += "is_dir=" + is_dir + "\n"
        return dir_string
    except Exception as e:
        return f"Error: {e}"


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)
