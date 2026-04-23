import requests
import cv2
import numpy as np
import os
#os.system("del c:/Users/gguic/Desktop/TCC/fotos/fotos1.jpg")

from cv2 import waitKey as wK
url = "http://192.168.1.109:8080"

def led(ip, option: str ="off"):
    # turn on or off the flash light
    if option =="on":
        return requests.get(url+":8080/enabletorch")
    return requests.get(url+":8080/disabletorch")

def getimage(path="c:/Users/gguic/Desktop/TCC/fotos/", file = "fotos.jpg"):
    
    url = "http://192.168.1.109:8080"
    #ip= input("complete o ip 192.168.")
    file = path+file  
    img_resp = requests.get(url+"/shot.jpg")
    img_arr = np.array(bytearray(img_resp.content))
    img = cv2.imdecode(img_arr, -1)
        
    y = int(img.shape[0])
    x = int(img.shape[1])

    cv2.imshow("androidCam", cv2.resize(img,(600,400)))

    # b = cv2.imwrite(file,img)
    # print("Image written to file-system : ", b)
    # print("File name: ", file)    
    
    if wK(10) == ord('c'):
        a= int(x/2)
        b= int(y/2)
        print ("x= " , x,"a = ", a,"y = ", y , "b = ", b)
        i = 0
        while (i==0): 
            img = cv2.line(img, (a,0), (a,y), (0, 255, 0), 3)
            img = cv2.line(img, (0,b), (x,b), (0, 255, 0), 3)
            cv2.imshow("vivi", cv2.resize(img,(600,400)))

            if wK(10) == ord('c'):
                i = 1
                cv2.destroyWindow("vivi")
    


cont = 0
while True:
    getimage(file="calib%s.jpg" % cont)
    
    if cv2.waitKey(1) == ord('s'):
        
        cont+= 1
    
    if cv2.waitKey(1) == ord('l'):
        led(url)

    if wK(10) == 27:
        cv2.destroyAllWindows()    
        break
        #"c:/Users/gguic/Desktop/TCC/fotos/fotos%s.jpg" % cont
