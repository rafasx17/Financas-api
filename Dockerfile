# Imagem base — Python 3.12 slim (menor tamanho, sem pacotes desnecessários)
FROM python:3.12-slim

# Diretório de trabalho dentro do container
WORKDIR /app

# Copia só o requirements primeiro — camada separada para cache
# Se o código mudar mas o requirements não, o Docker reaproveita essa camada
COPY requirements.txt .

# Instala dependências sem cache local (economiza espaço na imagem)
RUN pip install --no-cache-dir -r requirements.txt

# Copia o restante do código
COPY . .

# Porta que a aplicação vai escutar
EXPOSE 8000

# Comando para iniciar a aplicação
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
