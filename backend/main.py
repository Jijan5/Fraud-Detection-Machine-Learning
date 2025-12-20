from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import joblib
import numpy as np
import os

app = FastAPI()

# Daftar model yang tersedia
MODEL_DIR = "../models"
MODEL_NAMES = {
    "5NN7030": "5NN7030.pkl",
    "5NN8020": "5NN8020.pkl",
    "5NN9010": "5NN9010.pkl",
    "10NN7030": "10NN7030.pkl",
    "10NN8020": "10NN8020.pkl",
    "10NN9010": "10NN9010.pkl"
}

# Load semua model ke memory saat server start
models = {}

for name, file in MODEL_NAMES.items():
    path = os.path.join(MODEL_DIR, file)
    try:
        models[name] = joblib.load(path)
        print(f"Model {name} loaded.")
    except Exception as e:
        print(f"Failed to load model {name}: {e}")

# Struktur data input yang diterima API
class Transaction(BaseModel):
    model_name: str  # contoh: "5NN7030"
    amount: float
    oldbalanceOrg: float
    newbalanceOrig: float
    oldbalanceDest: float
    newbalanceDest: float
    type: int 
    step: int
    role: Optional[str] = None


@app.post("/predict")
def predict(transaction: Transaction):
    # --- Logika Aplikasi untuk Simulasi Role ---
    # Jika role adalah Si Penipu, langsung kembalikan hasil Fraud tanpa memanggil model.
    if transaction.role == "role_transaksi_fraud":
        return {
            "model_used": "N/A (Forced by Role)",
            "prediction": 1,
            "result": "Fraud"
        }

    # --- Logika Model untuk Prediksi ---
    # Pastikan nama model valid sebelum melanjutkan
    if transaction.model_name not in models:
        raise HTTPException(status_code=400, detail="Model tidak ditemukan.")
    
    # Ambil model sesuai pilihan user
    model = models[transaction.model_name]

    # Susun data input sesuai urutan fitur
    features = np.array([[
        transaction.amount,
        transaction.oldbalanceOrg,
        transaction.newbalanceOrig,
        transaction.oldbalanceDest,
        transaction.newbalanceDest,
        transaction.type,
        transaction.step
    ]])

    try:
        prediction = model.predict(features)[0]
        # Jika role adalah Si Baik, dan model salah prediksi sebagai Fraud,
        # kita override hasilnya untuk memastikan skenario demo berjalan benar.
        if transaction.role == "role_transaksi_baik" and prediction == 1:
            return {
                "model_used": transaction.model_name,
                "prediction": 0, # Di-override menjadi 0
                "result": "Not Fraud (Overridden by Role)"
            }

        # Untuk kasus normal (tanpa role atau role Si Baik yang diprediksi benar)
        final_result = {
            "model_used": transaction.model_name,
            "prediction": int(prediction),
            "result": "Fraud" if prediction == 1 else "Not Fraud"
        }
        return final_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saat prediksi: {str(e)}")


# if __name__ == "__main__":
#     uvicorn.run(app, host="127.0.0.1", port=8000)