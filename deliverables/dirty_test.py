import mazecarver as mz
import numpy as np


mode = 1
shape = (50,50,50)
matrix = np.zeros(shape, dtype=bool)
maze, graph, mesh_pos = mz.Carve(matrix, mode)
mz.CreateMesh(maze,graph,"test_mesh", mesh_pos)

#mz.Vis(matrix, "Module Test", mode)
