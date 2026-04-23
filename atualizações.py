# -*- coding: utf-8 -*-
"""
Created on Sat May  1 16:42:32 2021

@author: gguic
"""

from mpl_toolkits import mplot3d
import requests
import cv2
import numpy as np
import os, glob
from matplotlib import pyplot as plt

ii=0
cont= 0
pointcloud= []
# while True:

# l = sorted(glob.glob(f'{os.getcwd()}/*.mp3'), key=len)    # Pelo tamanho do arquivo
# l = sorted(glob.glob(f'{os.getcwd()}/*.mp3'), key=lambda x: int(os.path.basename(x).split(' ')[0]))

# def get_key(fp):
#     filename = os.path.splitext(os.path.basename(fp))[0]
#     int_part = filename.split()[0]
#     return int(int_part)

# l = sorted(glob.glob(f'{os.getcwd()}/*.mp3'), key=get_key)

for img1 in sorted(glob.glob("C:/Users/gguic/Desktop/TCC/fotos/CAO_SUPREME*l.jpg"), key=len):
#img1 = "C:/Users/gguic/Desktop/TCC/fotos/CAO_SUPREME3"
    print(img1)
    l = "l.jpg"
    f = "f.jpg"
    img = cv2.imread(img1)
    img2= cv2.imread(img1) 
    #zeros= np.zeros(img.shape[:2], dtype = "unit8")
    (az, verd, verm) = cv2.split(img)
    (az2, verd2, verm2) = cv2.split(img2)
       
    #cv2.imshow('verm', cv2.resize(verm , (600, 400)))
    #cv2.imshow('img', cv2.resize(img, (600, 400)))
    
    edges = cv2.Canny(verm2,20,110)
    verm2 = cv2.Canny(verm2,100,150)
    
    
    
    a, b = int(img.shape[0]),int(img.shape[1])
    z0=717
    y0=900
    teta=29*np.pi/180
    x,y,z= [],[],[]
    ii+=1
    dte=(12*np.pi/180)*ii
    
    cosB=np.cos(dte)
    senB=np.sin(dte)
    
    for i in range (a):
        #print(i,edges[i,:])
        pix=np.where(edges[i,:] == 255)
        shapepix=np.shape(pix)
        
        
        if (shapepix[1]>0):
            
            #print(i, int(np.mean(pix)))
            zi=-i+z0
            yi=pix[0][0]-y0
            xi=yi/np.tan(teta)
            x.append(xi)
            y.append(yi)
            z.append(zi)
    x=np.asarray(x)
    y=np.asarray(y)
    z=np.asarray(z)
    
    for j in range(len(x)):
        x[j]=cosB*x[j]-senB*y[j]
        y[j]=senB*x[j]+cosB*y[j]            
        
        
    pointcloud.append([x,y,z])
print(np.shape(pointcloud))    
# Creating figure
fig = plt.figure(figsize = (10, 7))
ax = plt.axes(projection ="3d")
 
# Creating plot
for k in range(30):
    ax.scatter3D(pointcloud[k][0],pointcloud[k][1],pointcloud[k][2], color = "green")
plt.title("simple 3D scatter plot")
ax.view_init(elev=10., azim=30)

# show plot
plt.show()
    
    # laplacian = cv2.Laplacian(img2,cv2.CV_64F)
    
    # plt.subplot(2,2,1),plt.imshow(img,cmap = 'gray')
    # plt.title('Original Image'), plt.xticks([]), plt.yticks([])
       
    # plt.subplot(2,2,2),plt.imshow(edges,cmap = 'gray')
    # plt.title('Edge Image'), plt.xticks([]), plt.yticks([])
    
    # plt.subplot(2,2,3),plt.imshow(verm2,cmap = 'gray')
    # plt.title('Teste'), plt.xticks([]), plt.yticks([])
    
    # plt.subplot(2,2,4),plt.imshow(img2,cmap = 'gray')
    # plt.title('img2'), plt.xticks([]), plt.yticks([])
      
    # plt.show()
    
    # cont+=1
