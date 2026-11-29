#Calls carver in a loop to generate n number of possible maps
#
# Authored by Zach Strahan
#

#args to run "python3 maps.py n [Collection Name]"
#n = number of maps to generate
#collection name = string for master directory for all maps

import sys
import os
import subprocess
import shutil
import pathlib

#if (len(sys.argv)<2):
#   print("errors in command args")
#   sys.exit(1)

numMaps = int(sys.argv[1])
#outerDir = sys.argv[2]
PYTHON_INT = sys.executable
processArgs = [PYTHON_INT, 'carver.py', '30', '30', '30', '1', '_', '0']
for i in range(numMaps):
    processArgs[6] = str(i)
    result = subprocess.run(processArgs)
    pathlib.Path("Test_"+str(i)).mkdir(parents=True, exist_ok=True)
    pathlib.Path("Testing_Battery").mkdir(parents=True, exist_ok=True)
    curDir = str(pathlib.Path.cwd())
    dirPath = curDir + ("/Test_"+str(i))
    outerDir = curDir + ("/Testing_Battery")
    stl_File = curDir + ("/Test " + str(i) + ".stl")
    png_file = curDir + ("/Test " + str(i) + ".png")
    shutil.move(stl_File, dirPath)
    shutil.move(png_file, dirPath)
    shutil.move(dirPath, outerDir)


def make_sdf(model_name):
    return f"""<?xml version="1.0" ?>
                <sdf version="1.6">
                <model name="{model_name}">
                    <!-- Set to true if it shouldn't move or react to gravity -->
                    <static>true</static> 

                    <link name="base_link">
                    <!-- Offset position (x y z r p y) of the link relative to model origin -->
                    <pose>0 0 0 0 0 0</pose>



                    <!-- 1. Collision boundaries (Handles physical interactions) -->
                    <collision name="collision">
                        <geometry>
                        <mesh>
                            <!-- Relative URI syntax based on Gazebo model folder structure -->
                            <uri>model://{model_name}/meshes/model.stl</uri>
                            <!-- STL files are often modeled in mm. Scale to meters (0.001) if necessary -->
                            <scale>0.001 0.001 0.001</scale> 
                        </mesh>
                        </geometry>
                    </collision>

                    <!-- 2. Visual appearance (What you see in the simulator) -->
                    <visual name="visual">
                        <geometry>
                        <mesh>
                            <uri>model://{model_name}/meshes/model.stl</uri>
                            <scale>1.0 1.0 1.0</scale>
                        </mesh>
                        </geometry>
                    </visual>
                    </link>
                </model>
                </sdf>
"""

def make_config(string):
    return f"""<?xml version="1.0"?>
                <model>
                <name>{string}</name>
                <version>1.0</version>
                <sdf version="1.6">model.sdf</sdf>
                <author>
                    <name>Your Name</name>
                    <email>your.email@domain.com</email>
                </author>
                <description>A template for a ROS 2 / Gazebo model referencing an STL file.</description>
                </model>
"""