# -*- coding: utf-8 -*-
"""
Created on Tue Apr 27 12:23:04 2021

@author: gguic
"""
import numpy as np
import cv2
import glob
import os
import open3d as o3d

# --- Lógica de Calibração ---

def calibrate_camera(calibration_path):
    """
    Lê as imagens de calibração (ex: 'calib*.jpg') de um diretório
    e retorna os parâmetros da câmera.
    """
    print(f"Iniciando calibração com imagens de {calibration_path}")
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
    lin = 7
    col = 7
    
    objp = np.zeros((col * lin, 3), np.float32)
    objp[:, :2] = np.mgrid[0:lin, 0:col].T.reshape(-1, 2)
    
    objpoints = []
    imgpoints = []
    
    calib_images = glob.glob(os.path.join(calibration_path, "calib*.jpg"))
    if not calib_images:
        print("Erro: Nenhuma imagem de calibração 'calib*.jpg' encontrada.")
        return None

    gray_shape = None

    for fname in calib_images:
        img = cv2.imread(fname)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray_shape = gray.shape[::-1]
        
        ret, corners = cv2.findChessboardCorners(gray, (lin, col), None)
        
        if ret:
            objpoints.append(objp)
            corners2 = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
            imgpoints.append(corners2)
        else:
            print(f"Não foi possível encontrar cantos em {fname}")

    if not objpoints:
        print("Erro: Nenhuma imagem de calibração foi processada com sucesso.")
        return None

    print(f"Calibrando com {len(objpoints)} imagens...")
    ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(objpoints, imgpoints, gray_shape, None, None)
    print("Calibração concluída.")
    return ret, mtx, dist

# --- Lógica de Geração de Superfície ---

def generate_surface(calibration_path, image_folder, image_prefix, output_stl_path):
    """
    Função principal refatorada do 'ler_img.py'.
    Usa Open3D para reconstrução de superfície.
    """
    
    # 1. Calibrar a Câmera
    calibration_data = calibrate_camera(calibration_path)
    if calibration_data is None:
        raise Exception("Falha na calibração da câmera.")
    ret, mtx, dist = calibration_data[0:3]

    # 2. Processar Imagens e Gerar Nuvem de Pontos
    
    # Encontrar os arquivos de imagem (ex: "nome_001l.jpg")
    image_files_pattern = os.path.join(image_folder, f"{image_prefix}*l.jpg")
    image_files = sorted(glob.glob(image_files_pattern), key=len)
    
    if not image_files:
        raise Exception(f"Nenhuma imagem encontrada com o padrão {image_files_pattern}")

    n = len(image_files)
    ang_step = (2 * np.pi) / n # Ângulo em radianos por passo
    print(f"Processando {n} imagens com passo angular de {ang_step} rad.")

    pointcloud_final = []

    for ii, img_path in enumerate(image_files):
        img1 = cv2.imread(img_path)
        if img1 is None:
            print(f"Erro ao ler {img_path}, pulando.")
            continue
            
        h, w = img1.shape[:2]
        
        # Corrigir distorção da imagem
        newcameramtx, roi = cv2.getOptimalNewCameraMatrix(mtx, dist, (w, h), 1, (w, h))
        mapx, mapy = cv2.initUndistortRectifyMap(mtx, dist, None, newcameramtx, (w, h), 5)
        dst = cv2.remap(img1, mapx, mapy, cv2.INTER_LINEAR)
        xr, yr, w, h = roi
        dst = dst[yr:yr + h, xr:xr + w]

        # Extrair canal vermelho (onde o laser está)
        (az, verd, verm) = cv2.split(dst)
        edges = cv2.Canny(verm, 20, 110) # Detecção de borda no laser

        # Parâmetros de reconstrução (do seu código original)
        a, b = int(dst.shape[0]), int(dst.shape[1])
        z0 = 645
        y0 = 949
        teta = 29 * np.pi / 180 # Ângulo do laser

        x_slice, y_slice, z_slice = [], [], []
        
        # Encontra os pontos do laser em cada linha da imagem
        for i in range(a):
            pix = np.where(edges[i, :] == 255)
            shapepix = np.shape(pix)

            if (shapepix[1] > 0):
                # Pega o ponto central do laser (se houver múltiplos)
                yi_img = pix[0][shapepix[1] // 2]
                
                zi = -i + z0
                yi = yi_img - y0
                xi = yi / np.tan(teta)

                # Filtros do seu código original
                if (yi >= -50 and yi <= 200 and zi >= 0):
                    x_slice.append(xi)
                    y_slice.append(yi)
                    z_slice.append(zi)

        if not x_slice:
            continue # Pula se esta fatia não tiver pontos
            
        # Converte a fatia de pontos para array numpy (N, 3)
        point0 = np.array([x_slice, y_slice, z_slice]).T

        # --- CORREÇÃO DA INCONSISTÊNCIA LÓGICA ---
        # A rotação 3D é aplicada de uma só vez.
        
        # Calcula a rotação para esta imagem (fatia)
        dte = ang_step * ii
        rvecs = np.asarray([0.0, 0.0, dte])
        R = cv2.Rodrigues(rvecs)[0] # Matriz de rotação 3x3

        # Aplica a rotação 3D a todos os pontos da fatia
        # (N, 3) @ (3, 3) -> (N, 3)
        point1_rotated = np.dot(point0, R)
        
        # O loop 'for j' foi REMOVIDO pois era redundante e incorreto.
        
        pointcloud_final.append(point1_rotated)

    if not pointcloud_final:
        raise Exception("Nenhum ponto 3D foi gerado.")

    # Concatena todas as fatias rotacionadas em uma única nuvem de pontos
    pts = np.concatenate(pointcloud_final, axis=0)
    print(f"Nuvem de pontos final gerada com {len(pts)} pontos.")

    # --- 3. MELHOR MÉTODO: Reconstrução de Superfície com Open3D ---

    # Criar o objeto PointCloud
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(pts)
    
    if not pcd.has_points():
        raise Exception("Falha ao criar nuvem de pontos Open3D.")

    # 2. Estimar Normais (Crucial para Poisson)
    print("Estimando normais...")
    # Ajuste 'radius' e 'max_nn' conforme a densidade da sua nuvem
    pcd.estimate_normals(
        search_param=o3d.geometry.KDTreeSearchParamHybrid(radius=5.0, max_nn=30)
    )
    pcd.orient_normals_consistent_tangent_plane(k=15)

    # 3. Aplicar Reconstrução de Superfície (Poisson)
    print("Aplicando Poisson surface reconstruction...")
    # 'depth' controla o nível de detalhe (8-10 é comum)
    mesh_poisson, densities = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(
        pcd, depth=9
    )

    # 4. Limpeza (Remover triângulos de baixa densidade)
    densities_arr = np.asarray(densities)
    quantile_cutoff = np.quantile(densities_arr, 0.05) # Remover 5% piores
    
    print(f"Removendo vértices com densidade < {quantile_cutoff}")
    vertices_to_remove = densities_arr < quantile_cutoff
    mesh_poisson.remove_vertices_by_mask(vertices_to_remove)
    
    mesh_poisson.compute_vertex_normals()

    # 5. Salvar a malha
    print(f"Salvando malha em {output_stl_path}")
    o3d.io.write_triangle_mesh(output_stl_path, mesh_poisson)
    
    print("Processamento concluído com sucesso.")

