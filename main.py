from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
import requests 
import os
import pandas as pd
import time
import asyncio

app = FastAPI(title="Thoth Python Worker")

# --- MODELOS DE DADOS ---

class TrainingRequest(BaseModel):
    file_path: str
    dataset_id: str

class Hyperparameters(BaseModel):
    epochs: int
    lr: float

class TrainJobRequest(BaseModel):
    dataset_path: str
    model_id: str
    base_model: str 
    hyperparameters: Hyperparameters = None # Campo opcional

# --- ROTAS ---

@app.get("/")
def read_root():
    return {"status": "Thoth Python Service is Awake"}

@app.post("/analyze")
def analyze_dataset(request: TrainingRequest):
    if not os.path.exists(request.file_path):
        raise HTTPException(status_code=404, detail="Arquivo sumiu.")
    # Lógica simplificada de análise
    return {"message": "Analisado", "dataset_id": request.dataset_id, "statistics": {"rows": 10}}


# --- O MOTOR DO TREINAMENTO ---

async def fake_training_process(model_id: str, params: Hyperparameters):
    """
    Simula o treinamento usando os parâmetros que vieram do Frontend.
    """
    print(f"🔥 [Job {model_id}] Iniciando o ritual de treinamento...")

    # 1. Configura as Epocas baseadas no que o usuário escolheu
    total_epochs = 3 # Padrão
    learning_rate = 0.0002 # Padrão

    if params:
        print(f"⚙️ Configurações Recebidas: Epochs={params.epochs} | LR={params.lr}")
        total_epochs = params.epochs
        learning_rate = params.lr
    
    # 2. Etapas Iniciais
    print(f"⚙️ [Job {model_id}] Carregando modelo base...")
    await asyncio.sleep(2)
    print(f"⚙️ [Job {model_id}] Tokenizando dataset...")
    await asyncio.sleep(2)

    # 3. Loop Dinâmico (Aqui está a mágica da barra de progresso real)
    for i in range(total_epochs):
        await asyncio.sleep(2) # Simula o tempo de processamento da GPU
        print(f"🚀 [Job {model_id}] Fine-Tuning Epoch {i+1}/{total_epochs} (LR: {learning_rate})")
    
    print(f"⚙️ [Job {model_id}] Validando e Salvando .gguf...")
    await asyncio.sleep(2)
    
    print(f"✅ [Job {model_id}] Treinamento Concluído! Avisando o Node...")

    # 4. Webhook para o Node (URL CORRIGIDA COM /api)
    try:
        requests.post('http://localhost:3001/models/webhook', json={
            "modelId": model_id,
            "status": "completed"
        })
        print("📡 Node avisado com sucesso: Status mudou para completed.")
    except Exception as e:
        print(f"❌ Falha ao avisar o Node: {e}")
        # Dica: Verifique se o Node está rodando na porta 3001


@app.post("/train")
async def start_training(request: TrainJobRequest, background_tasks: BackgroundTasks):
    print(f"Recebido pedido de treino para o modelo: {request.model_id}")
    
    # Verifica se o arquivo existe (Caminho absoluto vindo do Node)
    if not os.path.exists(request.dataset_path):
         print(f"❌ Erro: Arquivo não encontrado em {request.dataset_path}")
         raise HTTPException(status_code=404, detail="Dataset não encontrado no disco")

    # Inicia a tarefa em background passando os parâmetros
    background_tasks.add_task(fake_training_process, request.model_id, request.hyperparameters)

    return {"message": "Ritual iniciado.", "status": "processing", "model_id": request.model_id}