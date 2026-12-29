"""Visual infill for the courtyard sides of five DOT studies.

Use the game's eight-storey window rhythm, not a survey of private yards.
Coordinates in GLB-local metres. Only long exposed walls are listed, never
the common party walls. Vestibules are centred under existing canopy slabs.
"""
import numpy as np

# Rear segments (endpoints, side of directed segment), canopies (centre, outward direction).
DETAIL = {
 'BP-20209797': (
   [(2.6,-.7,5.2,-13.8,-1),(5.9,-17.4,7.5,-25.9,-1),
    (-26.5,-2.3,-17.9,-.6,-1),(-13.9,.2,-4.8,1.9,-1)],
   [(13.6,7.7,'E'),(-18.3,11.9,'S'),(17.7,-13,'E')]),
 'BP-20209762': (
   [(-2.2,5.7,0,-5.3,1),(.7,-9,2.4,-17.4,1),
    (.8,11,13.6,13.5,-1),(17.3,14.3,25.8,15.9,-1)],
   [(-7.3,-30,'W'),(-11.2,-9.4,'W'),(-7.5,21.8,'S'),
    (5.3,-27.5,'E'),(1.2,-7,'E'),(13.2,25.8,'S')]),
 'BP-20209509': (
   [(-19.6,-9.6,-11.1,-7.9,-1),(-7.4,-7.2,9.2,-3.9,-1),(12.9,-3.2,21.6,-1.4,-1)],
   [(-11.4,4.35,'S'),(9.05,8.35,'S')]),
 'BP-20209436': (
   [(-42.5,-3.5,-33.7,-1.8,1),(-30.1,-1.1,-13.1,2.2,1),(-9.5,3,-1,4.6,1),
    (-1.4,6.4,7.4,8.1,1),(11.1,8.8,28,12.2,1),(31.7,12.9,40.2,14.6,1)],
   [(-29.8,-13.6,'N'),(-9.1,-9.6,'N'),(11.4,-3.65,'N'),(31.95,.35,'N')]),
 'BP-20209720': (
   [(-29.7,5.6,-21.1,7.3,-1),(-17.3,8,-8.7,9.7,-1),
    (-.1,3,1.6,-5.6,-1),(2.3,-9.3,5.7,-26.1,-1),(6.4,-29.9,8.1,-38.4,-1)],
   [(9.9,15.65,'E'),(-21.5,19.65,'S'),(17.9,-25.7,'E'),(13.9,-5.3,'E')])
}

def infill(mid):
    walls,canopies=DETAIL[mid]
    vertices=[]
    indices=[]
    frame=(.67,.66,.58)
    glass=(.105,.161,.19)
    metal=(.08,.087,.085)
    def panel(origin,normal,width,lo,hi,depth,color,shift=0):
        nx,nz=normal
        x,z=origin
        start=len(vertices)
        for u,y in [(-width/2,lo),(width/2,lo),(width/2,hi),(-width/2,hi)]:
            vertices.append([x+(shift+u)*nz+depth*nx,y,z-(shift+u)*nx+depth*nz,
                             nx,0,nz,*color,0,0])
        indices.extend(start+i for i in (0,1,2,0,2,3))
    for x,z,a,b,side in walls:
        dx,dz=a-x,b-z
        length=np.hypot(dx,dz)
        normal=np.array([-dz,dx])*side/length
        count=int(length/3.5)
        for i in range(count):
            center=np.array([x,z])+np.array([dx,dz])*(i+.5)/count
            for floor in range(8):
                y=1.89+floor*2.94
                panel(center,normal,1.58,y,y+1.12,.083,frame)
                for shift in (-.37,.37):
                    panel(center,normal,.69,y+.06,y+1.06,.104,glass,shift)
    east=np.array([1.,.196])
    east/=np.linalg.norm(east)
    south=np.array([-east[1],east[0]])
    for x,z,direction in canopies:
        n={'E':east,'S':south,'W':-east,'N':-south}[direction]
        t=np.array([n[1],-n[0]])
        c=np.array([x,z])
        panel(c,n,2.35,-.3,2.56,.54,metal)
        for sign in (-1,1):
            panel(c+t*sign*1.175-n*.31,t*sign,1.7,-.3,2.56,0,metal)
            panel(c,n,.93,.01,2.35,.56,frame,sign*.49)
            panel(c,n,.79,.32,2.24,.58,glass,sign*.49)
            panel(c,n,.045,.95,1.35,.6,frame,sign*.18)
    return np.array(vertices,dtype='<f4'),np.array(indices,dtype='uint32')
