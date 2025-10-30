# Use uma imagem Python oficial (MUDANÇA AQUI!)
FROM python:3.10

# Define o diretório de trabalho
WORKDIR /app

# Instala dependências do sistema necessárias para OpenCV e Open3D
# As dependências podem ser diferentes para buster/bullseye
# libgl1-mesa-glx pode ser substituído por libglvnd0
RUN apt-get update && apt-get install -y \
    libglvnd0 \          
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copia o arquivo de requisitos
COPY requirements.txt .

# Instala as bibliotecas Python
RUN pip install --no-cache-dir -r requirements.txt

# Copia todo o código da aplicação
COPY . .

# Comando para iniciar o servidor web
CMD ["flask", "run", "--host=0.0.0.0"]