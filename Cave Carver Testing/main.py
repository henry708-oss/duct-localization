#a testing main


import mazecarver as mz
import numpy as np

mode = 1
shape = (50,50,50)
matrix = np.zeros(shape, dtype=bool)
mz.Carve(matrix, mode)
mz.Vis(matrix, "Module Test", mode)