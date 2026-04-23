import cv2
import numpy as np
 

captura = cv2.VideoCapture(0)
 
while True:
    ret, frame = captura.read()
    cv2.imshow("Video", frame)
   
    k = cv2.waitKey(30)
    x = int(frame.shape[1])
    y = int(frame.shape[0])    

    if k == ord('i'):
        print("largura da imagem: ", x)
        print("altura da imagem: ", y)
        print("abscissa e ordenada = " , x/2, y/2)

    if k == ord('o'):
        a= int(x/2)
        b= int(y/2)
        print ("a = ", a, "b = ", b)
        img = cv2.line(frame, (a,0), (a,y), (255, 0, 0))
        img = cv2.line(img, (0,b), (x,b), (0, 255, 0))
        cv2.imshow("vivi", img)

    if k == 27:
        break
 
captura.release()
cv2.destroyAllWindows()