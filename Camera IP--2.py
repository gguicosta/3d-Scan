import requests
import cv2
import numpy as np
import os, glob
#os.remove("c:/Users/gguic/Desktop/TCC/fotos/fotos*.jpg")

from cv2 import waitKey as wK

def led(url,ip, l):
    # turn on or off the flash light
    if l =="off":
        requests.get(url+ip+":8080/enabletorch")
        l = "on"
        return l

    elif l == "on": 
        requests.get(url+ip+":8080/disabletorch")
        l = "off"
        return l

def getimage(url, ip):
    

 
    img_resp = requests.get(url+ip+":8080/shot.jpg")
    img_arr = np.array(bytearray(img_resp.content))
    img = cv2.imdecode(img_arr, -1)
        
    y = int(img.shape[0])
    x = int(img.shape[1])

    


    
    if wK(1) == ord('c'):  #alinhar eixos da camera
        a= int(x/2)
        b= int(y/2)
        print ("x= " , x,"a = ", a,"y = ", y , "b = ", b)
        i = 0
        while (i==0): 
            img = cv2.line(img, (a,0), (a,y), (0, 255, 0), 3)
            img = cv2.line(img, (0,b), (x,b), (0, 255, 0), 3)
            cv2.imshow("vivi", cv2.resize(img,(600,400)))

            if wK() == ord('c'):
                i = 1
                cv2.destroyWindow("vivi")

    return img

    
url = "http://192.168." #1.109:8080/shot.jpg"
ip= "1.109" #input("complete o ip 192.168.")
path = "c:/Users/gguic/Desktop/TCC/fotos/"
cont = 0
file=path+"fotos%s.jpg" % cont
l="off"

while True:
    img = getimage(url=url, ip=ip)
    
    cv2.imshow("androidCam", cv2.resize(img,(600,400)))
    
    if cv2.waitKey(1) == ord('s'):  #tirar foto
        file=path+"uga%s.jpg" % cont
        b = cv2.imwrite(file,img)
        print("Image written to file-system : ", b)
        print("File name: ", file)            
        cont+= 1
    
    if cv2.waitKey(1) == ord('l'):
        l = led(url=url, ip=ip, l=l)



    if wK(1) == 27:
        
        cv2.destroyAllWindows()
        
        # a = input("Delete file? [S= sim // N= não]  ")
        # a = a.capitalize()
        # if (a[:1]=="S"):
        #     for file2 in glob.glob(path+"fotos*"):
        #         os.remove(file2)
        #         print("DELETED " + str(file2))
        break