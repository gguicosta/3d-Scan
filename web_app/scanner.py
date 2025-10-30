import requests
import cv2
import numpy as np
import os
import time

def get_image(ip_cam):
    """Captura uma imagem da câmera IP."""
    try:
        img_resp = requests.get(f"http://{ip_cam}:8080/shot.jpg", timeout=5)
        img_resp.raise_for_status() # Verifica se houve erro HTTP
        img_arr = np.array(bytearray(img_resp.content), dtype=np.uint8)
        img = cv2.imdecode(img_arr, -1)
        return img
    except requests.RequestException as e:
        print(f"Erro ao capturar imagem: {e}")
        return None

def trigger_step(ip_ard):
    """Envia comando para o Arduino dar um passo."""
    try:
        r = requests.get(f"http://{ip_ard}/passo", timeout=2)
        r.raise_for_status()
        print(f"Arduino step: {r.text}")
        return True
    except requests.RequestException as e:
        print(f"Erro ao acionar passo: {e}")
        return False

def set_laser(ip_ard, state):
    """Liga ou desliga o laser."""
    endpoint = "/laserON" if state else "/laserOFF"
    try:
        requests.get(f"http://{ip_ard}{endpoint}", timeout=2)
        print(f"Laser set to {state}")
    except requests.RequestException as e:
        print(f"Erro ao {endpoint}: {e}")

def execute_scan(ip_ard, ip_cam, output_path, nome_base, num_fotos):
    """
    Função principal refatorada do 'teste_scanner.py'.
    Recebe parâmetros em vez de usar input().
    """
    if num_fotos <= 0 or num_fotos > 128:
        print(f"Número de fotos inválido: {num_fotos}. Usando 32.")
        num_fotos = 32

    # 256 passos foi o valor do seu código original (128 * 2)
    # Assumindo 256 passos para 360 graus
    ppf = 256 / (2 * num_fotos) # Passo Por Foto (float)
    print(f"Passo por foto: {ppf}")
    Pm = 128 # Passos para meia volta
    P = 0
    o = ppf - int(ppf)
    sobr = 0
    cont = 0

    # Inicia o scan
    set_laser(ip_ard, True)
    time.sleep(1) # Espera o laser estabilizar

    while (cont < num_fotos):
        file = os.path.join(output_path, f"{nome_base}_{cont:03d}")
        
        # 1. Capturar Imagem
        img = get_image(ip_cam)
        if img is None:
            print(f"Falha ao capturar imagem {cont}, pulando.")
            continue # Tenta a próxima
            
        file_l = file + "l.jpg"
        b = cv2.imwrite(file_l, img)
        print(f"Imagem salva: {file_l} (Sucesso: {b})")

        # 2. Girar
        p = 0
        while (p < int(ppf)):
            if not trigger_step(ip_ard):
                print("Erro no motor, abortando scan.")
                set_laser(ip_ard, False)
                return
            p += 1
            P += 1
            if P >= Pm: break
        if P >= Pm: break
            
        sobr = sobr + o
        
        if (sobr >= 1):
            sobr = sobr - 1
            if not trigger_step(ip_ard):
                 print("Erro no motor (sobra), abortando scan.")
                 set_laser(ip_ard, False)
                 return
            P += 1
            
        cont += 1
        print(f"Foto {cont}/{num_fotos} concluída.")

    # Finaliza o scan
    set_laser(ip_ard, False)
    print("Scan concluído.")
