import cv2
import numpy as np
import requests
k = cv2.waitKey(30)


    #ip= input("complete o ip 192.168.")
cont = 0 
url = ("http://192.168.") #1.109:8080/shot.jpg")
ip = input ("complete o ip 192.168.")

while True:     

        
    img_resp = requests.get(url+ip+":8080/shot.jpg")
    img_arr = np.array(bytearray(img_resp.content))
    img = cv2.imdecode(img_arr, -1)

    cv2.imshow("androidCam", cv2.resize(img,(600,400)))
        
    y = int(img.shape[0])
    x = int(img.shape[1])
        
    file = ("C:/Users/gguic/Desktop/TCC/fotos/fotos%s", cont)

    if k == ord('s'):
        cv2.imwrite(file,img)
        b = cv2.imwrite(file,img)
        print("Image written to file-system : ", b)
        print("File name: ", file)
        cont+= 1

    if k == ord('o'):
        a= int(x/2)
        b= int(y/2)
        print ("x= " , x,"a = ", a,"y = ", y , "b = ", b)
        img = cv2.line(img, (a,0), (a,y), (255, 0, 0))
        img = cv2.line(img, (0,b), (x,b), (0, 255, 0))
        cv2.imshow("vivi", cv2.resize(img,(600,400)))

    if k == 27:
        break
