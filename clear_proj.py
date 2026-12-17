import os
import shutil

'''
Structure: vent_escape -->
When you build it user will be in the workspace --> inside is src folder --> inside is a folder vent escape
Gets the current the current directory, then traverse through vent escape to delete: worlds folder, models folder, and launch folder
Extension
'''

def clear_proj():
    workspace_dir = os.getcwd() # current directory
     # once i see it go inside, traverse, and delete
    target_dir = os.path.join(workspace_dir, "src", "vent_escape") # workspacedir/src/vent_esc.
    if os.path.isdir(target_dir) == False:
        print(f"Could not find: {target_dir}")
        return
    folders_to_delete = ["worlds", "maps", "launch"]

    for folder in folders_to_delete:
        folder_path = os.path.join(target_dir, folder) # # workspacedir/src/vent_esc./world ...
        # check first if the folder exist??
        if os.path.isdir(folder_path):
            # check for worlds, models, launch
            shutil.rmtree(folder_path)
            print(f"Deleted folder: {folder_path}")
        
        else:
            print(f"Folder does not exist: {folder_path}")

if __name__ == "__main__":
    clear_proj()






'''
Reference:
Find the current directory and file's directory [duplicate]: https://stackoverflow.com/questions/5137497/find-the-current-directory-and-files-directory
os.path -- Common pathname manipulations: https://docs.python.org/3/library/os.path.html
'''


    