import numpy as np
import cv2
import glob
from matplotlib import pyplot as plt
import matplotlib.image as mpimg
    # termination criteria
criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)

def calib (criteria):  
    lin = 7 # linha no CB
    col = 7 # coluna no CB
    # prepare object points, like (0,0,0), (1,0,0), (2,0,0) ....,(6,5,0)
    objp = np.zeros((col*lin,3), np.float32)
    objp[:,:2] = np.mgrid[0:lin,0:col].T.reshape(-1,2)
    
    # Arrays to store object points and image points from all the images.
    objpoints = [] # 3d point in real world space
    objp = objp.reshape(-1,1,3)
    imgpoints = [] # 2d points in image plane.
    
    cont= 0
    path = "c:/Users/gguic/Desktop/TCC/fotos/"
    for fname in sorted(glob.glob(path+"calib*"), key=len):
        print(fname)
        img = cv2.imread(fname)
        gray = cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
        # cv2.imshow('img', cv2.resize(gray,(600,400)))
    # Find the chess board corners
        ret, corners = cv2.findChessboardCorners(gray, (lin,col),None)
    
    # If found, add object points, image points (after refining them)
        if ret == True:
            objpoints.append(objp)
    
            corners2 = cv2.cornerSubPix(gray,corners,(11,11),(-1,-1),criteria)
            imgpoints.append(corners2)
    
        # Draw and display the corners
            # img2 = cv2.drawChessboardCorners(img, (lin,col), corners2, ret)
            # cv2.imshow('img2',cv2.resize(img2, (600,400)))
            # cv2.waitKey(500)
    
        else :
            print ("erro no ", fname) 
    
        cont+= 1
    
        if cv2.waitKey(10) == 27:
            cv2.destroyAllWindows()
            break
        
    cv2.destroyAllWindows()
    # print(objpoints), 
    # print("/nagora imagem/n")
    # print(imgpoints)
    ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(objpoints, imgpoints, gray.shape[::-1], None, None)    
    # print(ret), print(mtx), print(dist), print(rvecs), print(tvecs) # calibração camera
    
    print("calibrou")
    img = cv2.imread("c:/Users/gguic/Desktop/TCC/fotos/base33l.jpg")
    h = img.shape[0]
    w = img.shape[1]
    newcameramtx, roi=cv2.getOptimalNewCameraMatrix(mtx,dist,(w,h),1,(w,h))
    print(newcameramtx, roi)
    
    # undistort
    mapx,mapy = cv2.initUndistortRectifyMap(mtx,dist,None,newcameramtx,(w,h),5)
    dst = cv2.remap(img,mapx,mapy,cv2.INTER_LINEAR)
    
    # crop the image
    x,y,w,h = roi
    dst = dst[y:y+h, x:x+w]
    # asca = cv2.cvtColor(dst, cv2.COLOR_BGR2GRAY)
    # plt.imshow(asca)
    # plt.show()
    a=cv2.imwrite('c:/Users/gguic/Desktop/TCC/calibresultf.png',dst)
    print(a)

    # ver o erro
    mean_error = 0
    for i in range(len(objpoints)):
        imgpoints2, _ = cv2.projectPoints(objpoints[i], rvecs[i], tvecs[i], mtx, dist)
        error = cv2.norm(imgpoints[i], imgpoints2, cv2.NORM_L2)/len(imgpoints2)
        mean_error += error
    print( "total error: {}".format(mean_error/len(objpoints)) )
    return [ret, mtx, dist, rvecs, tvecs]


def save_coefficients(mtx, dist):
    path = "c:/Users/gguic/Desktop/TCC/calib"
    """ Save the camera matrix and the distortion coefficients to given path/file. """
    cv_file = cv2.FileStorage(path, cv2.FILE_STORAGE_WRITE)
    print("fez isso")
    cv_file.write("K", mtx)
    cv_file.write("D", dist)
    print("salvou os coeficientes")
    # note you *release* you don't close() a FileStorage object
    cv_file.release()
    
    
def load_coefficients(path):
    """ Loads camera matrix and distortion coefficients. """
    # FILE_STORAGE_READ
    cv_file = cv2.FileStorage(path, cv2.FILE_STORAGE_READ)

    # note we also have to specify the type to retrieve other wise we only get a
    # FileNode object back instead of a matrix
    camera_matrix = cv_file.getNode("K").mat()
    dist_matrix = cv_file.getNode("D").mat()

    cv_file.release()
    return [camera_matrix, dist_matrix]

ret, mtx, dist, rvecs, tvecs = calib (criteria)
print("saiu da função")
