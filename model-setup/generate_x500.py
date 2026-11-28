import math
import os
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

# This assumes spawn_gazebo.py is inside CSCI4551 not inside duct-localization
#This is from AI and it doesn't launch gazebo automatically yet.
proj_root = Path(__file__).resolve().parents[1]
models_path = proj_root.parent / "mrs_uav_gazebo_simulator" / "models"
os.environ["GZ_SIM_RESOURCE_PATH"] = (
    str(models_path) + os.pathsep
    + os.environ.get("GZ_SIM_RESOURCE_PATH", "")
)
env = Environment(
    loader = FileSystemLoader(str(models_path))
)
env.globals["math"] = math
env.globals["spawner_args"] = {}

template = env.get_template(
    "mrs_robots_description/sdf/drones/x500.sdf.jinja"
)

with open("x500.sdf", "w") as f:
    f.write(template.render())

print("Generated x500.sdf")