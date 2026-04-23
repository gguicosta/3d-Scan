import requests
import cv2
import numpy as np
import os, glob
#os.remove("c:/Users/gguic/Desktop/TCC/fotos/fotos*.jpg")

from cv2 import waitKey as wK


def getimage(url, ip):
    

 
    img_resp = requests.get(url+ip+":8080/shot.jpg")
    img_arr = np.array(bytearray(img_resp.content))
    img = cv2.imdecode(img_arr, -1)
        
    y = int(img.shape[0])
    x = int(img.shape[1])

    

    if wK(10) == ord('q'):
        print("entrou em j")

        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)

        # prepare object points, like (0,0,0), (1,0,0), (2,0,0) ....,(6,5,0)
        objp = np.zeros((6*7,3), np.float32)
        objp[:,:2] = np.mgrid[0:7,0:6].T.reshape(-1,2)

        # Arrays to store object points and image points from all the images.
        objpoints = [] # 3d point in real world space
        imgpoints = [] # 2d points in image plane.
    
        gray = cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
        cv2.imshow('img', cv2.resize(gray,(600,400)))

        # Find the chess board corners
        ret, corners = cv2.findChessboardCorners(gray, (4,4),None)

        # If found, add object points, image points (after refining them)
        if ret == True:
            objpoints.append(objp)

            corners2 = cv2.cornerSubPix(gray,corners,(11,11),(-1,-1),criteria)
            imgpoints.append(corners2)

            # Draw and display the corners
            img2 = cv2.drawChessboardCorners(img, (4,4), corners2,ret)
            cv2.imshow('img2',cv2.resize(img2, (600,400)))
        else:
            print("erro")
    if wK(10) == ord('c'):
        a= int(x/2)
        b= int(y/2)
        print ("x= " , x,"a = ", a,"y = ", y , "b = ", b)
        i = 0
        while (i==0): 
            img = cv2.line(img, (a,0), (a,y), (0, 255, 0), 3)
            img = cv2.line(img, (0,b), (x,b), (0, 255, 0), 3)
            cv2.imshow("vivi", cv2.resize(img,(600,400)))

            if wK(10) == ord('C'):
                i = 1
                cv2.destroyWindow("vivi")

    return img

    
url = "http://192.168." #.109:8080/shot.jpg"
ip= input("complete o ip 192.168.")
path = "c:/Users/gguic/Desktop/TCC/fotos/"
cont = 0
file=path+"fotos%s.jpg" % cont


while True:
    img = getimage(url=url, ip=ip)
    
    cv2.imshow("androidCam", cv2.resize(img,(600,400)))
    

      
  
    if wK(10) == 27:
        
        cv2.destroyAllWindows()
        break