
import pathlib
import shutil

curDir = str(pathlib.Path.cwd())
file_path = pathlib.Path(curDir + "/Project_Assets")

if file_path.is_dir():
    shutil.rmtree(curDir + "/Project_Assets", ignore_errors=True)
    print("All created assets removed")
else:
    print("Are you in the right directory?")
