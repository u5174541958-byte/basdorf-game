import numpy as np
def same_faces(P,sg):
    """group number per triangle: equal corners (2.5 mm raster) in any order and equal side"""
    q=np.round(P/.0025).astype(np.int64)+400000;k=(q[...,0]<<42)|(q[...,1]<<21)|q[...,2];k=np.sort(k,axis=1);r=np.ascontiguousarray(np.c_[k,sg.astype(np.int64)]);return np.unique(r.view(np.dtype((np.void,r.dtype.itemsize*4))).ravel(),return_index=True,return_inverse=True,return_counts=True)
