#
#launch file for project CSCI_4551
#
# Zach Strahan, Kellan Henry
#
#

#----- DEPENDENCIES -----

import mazecarver as mz
import numpy as np
import sys
import shutil
import pathlib
import open3d


#----- HELPER FUNCS -----

def make_config(model_name: str):
    pass

def make_sdf(model_name: str):
    pass

def make_points(stle_file):
    pass


#----- MAIN -----

#setup dirs
    #project Assets
        #gazebo resources
            #modelname folder
                #meshes
            #config
            #sdf
        #pickle - graph data
        #points - .pcd for localization
if (len(sys.argv)<3):
  print("Error: Bad Args")
  print("Usage: python3 project_go.py mapsize model_name")
  print ("EG: python3 project_go.py 80 myModel")
  sys.exit(1)

model_name = sys.argv[2]
curDir = str(pathlib.Path.cwd())
pathlib.Path(curDir + "/Project_Assets").mkdir(parents=True, exist_ok=True)
pathlib.Path(curDir + "/Project_Assets/Gazebo_resources").mkdir(parents=True, exist_ok=True)
pathlib.Path(curDir + f"/Project_Assets/Gazebo_resources/{model_name}").mkdir(parents=True, exist_ok=True)
pathlib.Path(curDir + f"/Project_Assets/Gazebo_resources/{model_name}/meshes").mkdir(parents=True, exist_ok=True)

#npzeros
#mode = 1
#input arg int n string model_name


#creates maze
#creats stl from maze
#creates config and sdf
# create pcd