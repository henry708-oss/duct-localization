#Fork of carver.py that lets it be used as a module
#
# Authored by Zach Strahan
#
# Graph construction logic by Kellen Henry

import sys
import pickle
import random
import math
import numpy as np
import matplotlib.pyplot as plt
import trimesh as tri
from skimage import measure
import graph as g
import rtree

#----- BEARING -----
def _GetNewBearing():
    newBearing = random.randint(1,6)
    return newBearing

#----- WALK -----
def _Walk(position: list, canTurn: bool, shape:tuple):
    #bounds checks flags
    posX = False
    negX = False
    posY = False
    negY = False
    posZ = False
    negZ = False
    if (position[0]+3 < shape[0]-2):
        posX = True
    if (position[0]-3 > 1):
        negX = True
    if (position[1]+3 < shape[1]-2):
        posY = True
    if (position[1]-3 > 1):
        negY = True
    if (position[2]+3 < shape[2]-2):
        posZ = True
    if (position[2]-3 > 1):
        negZ = True

    moved = False
    if canTurn:
        position[3] = _GetNewBearing()
    while(not moved):
        match position[3]:
            case 1: #pos x
                if posX:
                    position[0] +=3
                    moved = True
                else:
                    position[3] += 2 #swithc to posY
            case 2:# neg x
                if negX:
                    position[0] -= 3
                    moved = True
                else:
                    position[3] += 2 #switch to negY
            case 3:#pos y
                if posY:
                    position[1] += 3
                    moved = True
                else:
                    position[3] += 2 #switch to posZ
            case 4: #neg y
                if negY:
                    position[1] -= 3
                    moved = True
                else:
                    position[3] += 2 #swith to negZ
            case 5:#pos z
                if posZ:
                    position[2] += 3
                    moved = True
                else:
                    position[3] = 2 #switch to negX
            case 6:# neg z
                if negZ:
                    position[2] -=3
                    moved = True
                else:
                    position[3] = 1 #switch to posX

    
#----- BORE -----
# "Digs" through the volume to create tunnels. 
# Fairly brute force, but it verifies all "blocks" in the 3x3 centered on 
# current_pose are legal accesses, and then toggles them. 
def _Bore(matrix, current_pos:list, shape: tuple, mode:int, dirty: list):
    matrix[current_pos[0],current_pos[1],current_pos[2]] = mode #sets current_pose cube to hollow

    #sets flags for bounds checks
    negX = False
    negY = False
    negZ = False
    posX = False
    posY = False
    posZ = False
    if(current_pos[0]-1 >=0):
          negX = True
    if(current_pos[0]+1 < shape[0]):
          posX = True
    if(current_pos[1]-1 >=0):
          negY = True
    if(current_pos[1]+1 < shape[1]):
          posY = True 
    if(current_pos[2]-1 >=0):
          negZ = True
    if(current_pos[2]+1 < shape[2]):
          posZ = True

    #DELETE BLOCKS
    #If block is dirty, then that block is skipped.
    match current_pos[3]:
        case 1|2: #Bearing on X axis. DityBlocks need to be on Y/Z diffs
            ## FIRST LAYER
            # 1: -x,-y,-z
            if negX and negY and negZ:
                matrix[current_pos[0]-1,current_pos[1]-1,current_pos[2]-1] = mode
            # 2: x,-y,-z
            if negY and negZ and (1 not in dirty):
                matrix[current_pos[0],current_pos[1]-1,current_pos[2]-1] = mode
            # 3: +x,-y,-z
            if posX and negY and negZ:
                matrix[current_pos[0]+1,current_pos[1]-1,current_pos[2]-1] = mode
            # 4:-x,y,-z
            if negX and negZ:
                matrix[current_pos[0]-1,current_pos[1],current_pos[2]-1] = mode
            # 5: x,y,-z ## bottom middle
            if negZ and (2 not in dirty):
                matrix[current_pos[0],current_pos[1],current_pos[2]-1] = mode
            # 6: +x,y,-z
            if posX and negZ:
                matrix[current_pos[0]+1,current_pos[1],current_pos[2]-1] = mode
            # 7: -x,+y,-z
            if negX and posY and negZ:
                matrix[current_pos[0]-1,current_pos[1]+1,current_pos[2]-1] = mode
            # 8: x, +y, -z
            if posY and negZ and (3 not in dirty):
                matrix[current_pos[0],current_pos[1]+1,current_pos[2]-1] = mode
            # 9: +x, +y, -z
            if posX and posY and negZ:
                matrix[current_pos[0]+1,current_pos[1]+1,current_pos[2]-1] = mode
        
            ## SECOND LAYER
            # 10: -x,-y,z
            if negX and negY:
                matrix[current_pos[0]-1,current_pos[1]-1,current_pos[2]] = mode
            # 11: x,-y,z
            if  negY and (4 not in dirty):
                matrix[current_pos[0],current_pos[1]-1,current_pos[2]] = mode
            # 12: +x,-y,z
            if posX and negY:
                matrix[current_pos[0]+1,current_pos[1]-1,current_pos[2]] = mode
            # 13: -x,y,z
            if negX :
                matrix[current_pos[0]-1,current_pos[1],current_pos[2]] = mode
            # 14: x,y,z --- SELF, SKIP
            # 15: +x,y,z
            if posX:
                matrix[current_pos[0]+1,current_pos[1],current_pos[2]] = mode
            # 16: -x,+y,z
            if negX and posY:
                matrix[current_pos[0]-1,current_pos[1]+1,current_pos[2]] = mode
            # 17: x,+y,z
            if posY and (5 not in dirty):
                matrix[current_pos[0],current_pos[1]+1,current_pos[2]] = mode
            # 18: +x,+y,z
            if posX and posY:
                matrix[current_pos[0]+1,current_pos[1]+1,current_pos[2]] = mode
        
            ## THIRD LAYER
            # 19: -x,-y,+z
            if negX and negY and posZ:
                matrix[current_pos[0]-1,current_pos[1]-1,current_pos[2]+1] = mode
            # 20: x,-y,+z
            if negY and posZ and (6 not in dirty):
                matrix[current_pos[0],current_pos[1]-1,current_pos[2]+1] = mode
            # 21: +x,-y,+z
            if posX and negY and posZ:
                matrix[current_pos[0]+1,current_pos[1]-1,current_pos[2]+1] = mode
            # 22: -x,y,+z
            if negX and posZ:
                matrix[current_pos[0]-1,current_pos[1],current_pos[2]+1] = mode
            # 23: x,y,+z
            if posZ and (7 not in dirty):
                matrix[current_pos[0],current_pos[1],current_pos[2]+1] = mode
            # 24: +x,y,+z
            if posX and posZ:
                matrix[current_pos[0]+1,current_pos[1],current_pos[2]+1] = mode
        
            # 25: -x,+y,+z mz.CreateMesh
            if negX and posY and posZ:
                matrix[current_pos[0]-1,current_pos[1]+1,current_pos[2]+1] = mode
            # 26: x,+y,+z
            if posY and posZ and (8 not in dirty):
                matrix[current_pos[0],current_pos[1]+1,current_pos[2]+1] = mode
            # 27: +x,+y,+z
            if posX and posY and posZ:
                matrix[current_pos[0]+1,current_pos[1]+1,current_pos[2]+1] = mode

        case 3|4: #Bearing on Y axis, DirtyBlocks need to be on x/z diffs
            ## FIRST LAYER
            # 1: -x,-y,-z
            if negX and negY and negZ:
                matrix[current_pos[0]-1,current_pos[1]-1,current_pos[2]-1] = mode
            # 2: x,-y,-z
            if negY and negZ:
                matrix[current_pos[0],current_pos[1]-1,current_pos[2]-1] = mode
            # 3: +x,-y,-z
            if posX and negY and negZ:
                matrix[current_pos[0]+1,current_pos[1]-1,current_pos[2]-1] = mode
            # 4:-x,y,-z
            if negX and negZ and (1 not in dirty):
                matrix[current_pos[0]-1,current_pos[1],current_pos[2]-1] = mode
            # 5: x,y,-z ## bottom middle
            if negZ and (2 not in dirty):
                matrix[current_pos[0],current_pos[1],current_pos[2]-1] = mode
            # 6: +x,y,-z
            if posX and negZ and (3 not in dirty):
                matrix[current_pos[0]+1,current_pos[1],current_pos[2]-1] = mode
            # 7: -x,+y,-z
            if negX and posY and negZ:
                matrix[current_pos[0]-1,current_pos[1]+1,current_pos[2]-1] = mode
            # 8: x, +y, -z
            if posY and negZ:
                matrix[current_pos[0],current_pos[1]+1,current_pos[2]-1] = mode
            # 9: +x, +y, -z
            if posX and posY and negZ:
                matrix[current_pos[0]+1,current_pos[1]+1,current_pos[2]-1] = mode
        
            ## SECOND LAYER
            # 10: -x,-y,z
            if negX and negY:
                matrix[current_pos[0]-1,current_pos[1]-1,current_pos[2]] = mode
            # 11: x,-y,z
            if  negY:
                matrix[current_pos[0],current_pos[1]-1,current_pos[2]] = mode
            # 12: +x,-y,z
            if posX and negY:
                matrix[current_pos[0]+1,current_pos[1]-1,current_pos[2]] = mode
            # 13: -x,y,z
            if negX and (4 not in dirty):
                matrix[current_pos[0]-1,current_pos[1],current_pos[2]] = mode
            # 14: x,y,z --- SELF, SKIP
            # 15: +x,y,z
            if posX and (5 not in dirty):
                matrix[current_pos[0]+1,current_pos[1],current_pos[2]] = mode
            # 16: -x,+y,z
            if negX and posY:
                matrix[current_pos[0]-1,current_pos[1]+1,current_pos[2]] = mode
            # 17: x,+y,z
            if posY:
                matrix[current_pos[0],current_pos[1]+1,current_pos[2]] = mode
            # 18: +x,+y,z
            if posX and posY:
                matrix[current_pos[0]+1,current_pos[1]+1,current_pos[2]] = mode
        
            ## THIRD LAYER
            # 19: -x,-y,+z
            if negX and negY and posZ:
                matrix[current_pos[0]-1,current_pos[1]-1,current_pos[2]+1] = mode
            # 20: x,-y,+z
            if negY and posZ:
                matrix[current_pos[0],current_pos[1]-1,current_pos[2]+1] = mode
            # 21: +x,-y,+z
            if posX and negY and posZ:
                matrix[current_pos[0]+1,current_pos[1]-1,current_pos[2]+1] = mode
            # 22: -x,y,+z
            if negX and posZ and (6 not in dirty):
                matrix[current_pos[0]-1,current_pos[1],current_pos[2]+1] = mode
            # 23: x,y,+z
            if posZ and (7 not in dirty):
                matrix[current_pos[0],current_pos[1],current_pos[2]+1] = mode
            # 24: +x,y,+z
            if posX and posZ and (8 not in dirty):
                matrix[current_pos[0]+1,current_pos[1],current_pos[2]+1] = mode
        
            # 25: -x,+y,+z mz.CreateMesh
            if negX and posY and posZ:
                matrix[current_pos[0]-1,current_pos[1]+1,current_pos[2]+1] = mode
            # 26: x,+y,+z
            if posY and posZ:
                matrix[current_pos[0],current_pos[1]+1,current_pos[2]+1] = mode
            # 27: +x,+y,+z
            if posX and posY and posZ:
                matrix[current_pos[0]+1,current_pos[1]+1,current_pos[2]+1] = mode

        case 5|6: #Bearing on Z axis, DirtyBlocks need to be on x/y diffs    
            ## FIRST LAYER
            # 1: -x,-y,-z
            if negX and negY and negZ:
                matrix[current_pos[0]-1,current_pos[1]-1,current_pos[2]-1] = mode
            # 2: x,-y,-z
            if negY and negZ:
                matrix[current_pos[0],current_pos[1]-1,current_pos[2]-1] = mode
            # 3: +x,-y,-z
            if posX and negY and negZ:
                matrix[current_pos[0]+1,current_pos[1]-1,current_pos[2]-1] = mode
            # 4:-x,y,-z
            if negX and negZ:
                matrix[current_pos[0]-1,current_pos[1],current_pos[2]-1] = mode
            # 5: x,y,-z ## bottom middle
            if negZ:
                matrix[current_pos[0],current_pos[1],current_pos[2]-1] = mode
            # 6: +x,y,-z
            if posX and negZ:
                matrix[current_pos[0]+1,current_pos[1],current_pos[2]-1] = mode
            # 7: -x,+y,-z
            if negX and posY and negZ:
                matrix[current_pos[0]-1,current_pos[1]+1,current_pos[2]-1] = mode
            # 8: x, +y, -z
            if posY and negZ:
                matrix[current_pos[0],current_pos[1]+1,current_pos[2]-1] = mode
            # 9: +x, +y, -z
            if posX and posY and negZ:
                matrix[current_pos[0]+1,current_pos[1]+1,current_pos[2]-1] = mode
        
            ## SECOND LAYER
            # 10: -x,-y,z
            if negX and negY and (1 not in dirty):
                matrix[current_pos[0]-1,current_pos[1]-1,current_pos[2]] = mode
            # 11: x,-y,z
            if  negY and (2 not in dirty):
                matrix[current_pos[0],current_pos[1]-1,current_pos[2]] = mode
            # 12: +x,-y,z
            if posX and negY and (3 not in dirty):
                matrix[current_pos[0]+1,current_pos[1]-1,current_pos[2]] = mode
            # 13: -x,y,z
            if negX and (4 not in dirty):
                matrix[current_pos[0]-1,current_pos[1],current_pos[2]] = mode
            # 14: x,y,z --- SELF, SKIP
            # 15: +x,y,z
            if posX and (5 not in dirty):
                matrix[current_pos[0]+1,current_pos[1],current_pos[2]] = mode
            # 16: -x,+y,z
            if negX and posY and (6 not in dirty):
                matrix[current_pos[0]-1,current_pos[1]+1,current_pos[2]] = mode
            # 17: x,+y,z
            if posY and (7 not in dirty):
                matrix[current_pos[0],current_pos[1]+1,current_pos[2]] = mode
            # 18: +x,+y,z
            if posX and posY and (8 not in dirty):
                matrix[current_pos[0]+1,current_pos[1]+1,current_pos[2]] = mode
        
            ## THIRD LAYER
            # 19: -x,-y,+z
            if negX and negY and posZ:
                matrix[current_pos[0]-1,current_pos[1]-1,current_pos[2]+1] = mode
            # 20: x,-y,+z
            if negY and posZ:
                matrix[current_pos[0],current_pos[1]-1,current_pos[2]+1] = mode
            # 21: +x,-y,+z
            if posX and negY and posZ:
                matrix[current_pos[0]+1,current_pos[1]-1,current_pos[2]+1] = mode
            # 22: -x,y,+z
            if negX and posZ:
                matrix[current_pos[0]-1,current_pos[1],current_pos[2]+1] = mode
            # 23: x,y,+z
            if posZ :
                matrix[current_pos[0],current_pos[1],current_pos[2]+1] = mode
            # 24: +x,y,+z
            if posX and posZ:
                matrix[current_pos[0]+1,current_pos[1],current_pos[2]+1] = mode
        
            # 25: -x,+y,+z mz.CreateMesh
            if negX and posY and posZ:
                matrix[current_pos[0]-1,current_pos[1]+1,current_pos[2]+1] = mode
            # 26: x,+y,+z
            if posY and posZ:
                matrix[current_pos[0],current_pos[1]+1,current_pos[2]+1] = mode
            # 27: +x,+y,+z
            if posX and posY and posZ:
                matrix[current_pos[0]+1,current_pos[1]+1,current_pos[2]+1] = mode

# Function _ClearFloatingBlocks, Adapted from a gemini AI 
# summary of "Effeciently toggle to true all cells in 
# subregion where each orthoganal neighbor is true numpy"
# Used to avoid an N**3 loop over entire matrix
# deletes any "Floaters" left over from dirtyBore
# This only happens when the bore creates a large cavern
def _ClearFloatingBlocks(matrix):
    any_neighbor_true = (
    matrix[:-2, 1:-1, 1:-1]
    & matrix[2:, 1:-1, 1:-1]
    & matrix[1:-1, :-2, 1:-1]
    & matrix[1:-1, 2:, 1:-1]
    & matrix[1:-1, 1:-1, :-2]
    & matrix[1:-1, 1:-1, 2:]
)
    matrix[1:-1, 1:-1, 1:-1] |= any_neighbor_true

# clears the centerline of the maze
# Iterates through bore poses and guarantees that all 
# blocks on axis bearing are clear
def _CleanBore(matrix, poseStack:list, mode):
    while poseStack:
        pose = poseStack.pop()
        match pose[3]:
            case 1|2:
                matrix[pose[0],pose[1],pose[2]] = mode
                matrix[pose[0]-1,pose[1],pose[2]] = mode
                matrix[pose[0]+1,pose[1],pose[2]] = mode
            case 3|4:
                matrix[pose[0],pose[1],pose[2]] = mode
                matrix[pose[0],pose[1]-1,pose[2]] = mode
                matrix[pose[0],pose[1]+1,pose[2]] = mode
            case 5|6:
                matrix[pose[0],pose[1],pose[2]] = mode
                matrix[pose[0],pose[1],pose[2]-1] = mode
                matrix[pose[0],pose[1],pose[2]+1] = mode
        # This second match catches blocks on the centerline
        # caused by a pivot
        if poseStack and pose[3] != poseStack[-1][3]:
            match poseStack[-1][3]:
                case 1|2:
                    matrix[poseStack[-1][0],poseStack[-1][1],poseStack[-1][2]] = mode
                    matrix[poseStack[-1][0]-1,poseStack[-1][1],poseStack[-1][2]] = mode
                    matrix[poseStack[-1][0]+1,poseStack[-1][1],poseStack[-1][2]] = mode
                case 3|4:
                    matrix[poseStack[-1][0],poseStack[-1][1],poseStack[-1][2]] = mode
                    matrix[poseStack[-1][0],poseStack[-1][1]-1,poseStack[-1][2]] = mode
                    matrix[poseStack[-1][0],poseStack[-1][1]+1,poseStack[-1][2]] = mode
                case 5|6:
                    matrix[poseStack[-1][0],poseStack[-1][1],poseStack[-1][2]] = mode
                    matrix[poseStack[-1][0],poseStack[-1][1],poseStack[-1][2]-1] = mode
                    matrix[poseStack[-1][0],poseStack[-1][1],poseStack[-1][2]+1] = mode


#----- CARVE -----
#The main carver function called from main. 
#Uses, Bore, Walk, and GetNewBearing internally
#Args:
# matrix: A 3d Numpy Array of at least size 30x30x30
# mode: Int value to set mat to. Can be 1 or 0. Should by opposite value of mat.
# Returns the carved matrix on success, None on error.
def Carve(matrix, mode:int):
    shape = np.shape(matrix) # shape[0]=x,[1] = y,[2] = z
    if shape[0] < 30 or shape[1] < 30 or shape[2] < 30:
        return None

    if mode != 0 and mode != 1:
        return None
    #create random starting point on the X,Z plane at least 6 voxels in to the solid
    cur_x = random.randint(6, shape[0]-7)
    cur_y = 4
    cur_z = random.randint(6, shape[2]-7)

    #bearing determines which way the "drill" moves. 1 = pos x, 2 neg x, 3 pos y, 4 neg y, 5 pos z, 6 neg z
    #always starts drilling into the cube, so positive y
    cur_bearing = 3
    cur_pos = [cur_x, cur_y, cur_z, cur_bearing]
    set_pos = cur_pos.copy()
    #print(cur_pos)

    #digs out exit channel
    for i in range(5):
        _Bore(matrix,set_pos, shape, mode, [])
        set_pos[1]-=1

    position_string = g.getPositionString(set_pos)
    maze_graph = g.Graph({
                position_string: g.Node(set_pos.copy())
                })

    most_recent = maze_graph.dict[position_string]

    maze_graph.start = most_recent
    
    #add node following the short path from entrace, only instance where a node thats
    #not necessarily an intersection is created

    new = g.Node(cur_pos.copy())


    #maybe this is clunky, but adds new node to the node youre departing from and node you're 
    #approaching seperately 
    #im just trying to get this code pushed and documented but later ill update this
    #so that one function call updates the edge for both nodes
    most_recent.update_edge(3, g.Edge(new, 5))

    most_recent = new

    running = True
    canTurn = False
    iters = math.floor(min(shape)**1.65)#based on visuals, this ratio seems good.
    poseStack = []
    while(running):
        #keeps track of old position to in order to leave the base code as untouched as possible
        #If a turn happens will take old position and leave a node there since that is the
        #actual intersection point
        old_pos = cur_pos.copy()
        poseStack.append(cur_pos.copy())#a stack of all seen poses. Used for CleanBore in final steps
        dirtyBore = []
        dirtBias = random.randint(0,2)# 33% chance to leave at least 1 block uncut
        match dirtBias:
            case 2:
                for i in range(5):#this value might need some tuning
                    dirtyBlock = random.randint(1,8)
                    if dirtyBlock not in dirtyBore:
                        dirtyBore.append(dirtyBlock)
            case _:
                pass
          
        turnBias = random.randint(0,4) #about a %20 chance to fork path on each iteration
        match turnBias:                #creates a bias toward straight channels
            case 4:
                canTurn = True
                _Walk(cur_pos, canTurn, shape)
                canTurn = False
            case _:
                _Walk(cur_pos, canTurn, shape)
        
        _Bore(matrix, cur_pos, shape, mode, dirtyBore)

        #----- Graph logic -----

        #check if a turn happened ie old bearing != new bearing
        didTurn = False
        if(old_pos[3] != cur_pos[3]):
            didTurn = True
        
        if (didTurn):
            #if we turned, add a node at the intersection point to the graph
            #also check if there's already node there
            position_string = g.getPositionString(old_pos)
            if position_string in maze_graph.dict:
                new = maze_graph.dict[position_string]
            else:
                new = g.Node(old_pos.copy())
                maze_graph.dict[position_string] = new

                # i realized we also need to check every axis of the new node for previously carved
                # paths it may intersect, check axis will do this and update edges accordingly
                g.checkAxis(matrix, maze_graph.dict, new, 0, mode)
                g.checkAxis(matrix, maze_graph.dict, new, 1, mode)
                g.checkAxis(matrix, maze_graph.dict, new, 2, mode)

            #distance needs the shared axis to calculate distance
            #which is the bearing of old_pos as that is the axis coming from the most recent met/placed node
            dist = g.getDistance(old_pos[3], most_recent.pos, old_pos)
            most_recent.update_edge(old_pos[3], g.Edge(new, dist))
            most_recent = new

        # this is outside a conditional in the case that we turn and place a node at oldpos
        # but theres also a previously existing node at the place we just walked to

        position_string = g.getPositionString(cur_pos)
        if position_string in maze_graph.dict:
            dist = g.getDistance(cur_pos[3], most_recent.pos, cur_pos)
            most_recent.update_edge(cur_pos[3], g.Edge(maze_graph.dict[position_string], dist))
            most_recent = maze_graph.dict[position_string]

        iters-=1
        if iters < 0: 
            running = False
    #cleanup on the tunnels
    _CleanBore(matrix, poseStack, mode)
    _ClearFloatingBlocks(matrix)
    return matrix, maze_graph, set_pos

#----- MESH -----
# Integrates elements from Ai summary of "Convert Numpy Array to STL, watertight"
def CreateMesh(matrix, graph, model_name: str, starting_pos:list):
    del starting_pos[-1]
    # Convert 1s and 0s to boolean grid
    grid = np.asarray(matrix, dtype=bool)
    
    # Get coordinates of all solid (1) voxels
    centers = np.argwhere(grid)
    
    # Generate a single watertight surface mesh with zero interior walls
    mesh = tri.voxel.ops.multibox(centers, pitch=1.0, remove_internal_faces=True)
    outputfile = model_name + ".stl"

    # Following adapted from AI summary of "Delete specific plane of mesh"
    # guarantees exit is preserved
    facets = mesh.facets
    facet_normals = mesh.facets_normal
    target_point = np.array([starting_pos])
    _, _, closest_face = mesh.nearest.on_surface(target_point)
    target_face_idx = closest_face[0]
    plane_to_remove = None
    for facet in facets:
        if target_face_idx in facet:
            plane_to_remove = facet
            break
    keep_mask = np.ones(len(mesh.faces), dtype=bool)
    if plane_to_remove is not None:
        keep_mask[plane_to_remove] = False
    mesh.update_faces(keep_mask)
    mesh.remove_unreferenced_vertices()

    mesh.export(outputfile)

    with open(f"{model_name}.pkl", "wb") as file:
        pickle.dump(graph, file)

#----- VISUALIZER -----
def Vis(matrix, name, flag):
    #implementation adapted from a google AI summary. Used in testing carver to verify output.
    fig = plt.figure(figsize=(8, 6))
    ax = fig.add_subplot(111, projection='3d')

    # Render the matrix as solid voxels
    # 'edgecolor': if none, does not render. if 'k' renders grid lines
    # alpha controls transparency. 
    ax.voxels(matrix, edgecolor=None, facecolors='cyan', alpha=0.3)

    # Set labels and show
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    ax.set_title("Carver: Test" + name + "Demo")
    plt.savefig("Test "+name+".png")
    if flag:
        plt.show()


