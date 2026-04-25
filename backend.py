from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pickle
import pandas as pd
import warnings
import os

warnings.filterwarnings('ignore')

# Monkey patch for the scikit-learn version mismatch issue Model -> 1.2 vs 1.8
import sklearn.compose._column_transformer as ct
class _RemainderColsList(list):
    pass
ct._RemainderColsList = _RemainderColsList

app = FastAPI(title="Gym Calories Prediction API")

# Load model
MODEL_PATH = "gradient_boosting_model.pkl"
model = None

@app.on_event("startup")
def load_model():
    global model
    if os.path.exists(MODEL_PATH):
        with open(MODEL_PATH, "rb") as f:
            model = pickle.load(f)
    else:
        print(f"Warning: Model not found at {MODEL_PATH}")

class GymData(BaseModel):
    Age: int
    Gender: str
    Weight: float
    Height: float
    Max_BPM: float
    Avg_BPM: float
    Resting_BPM: float
    Session_Duration: float
    Workout_Type: str
    Fat_Percentage: float
    Water_Intake: float
    Workout_Frequency: int
    Experience_Level: int
    BMI: float

@app.post("/predict")
def predict_calories(data: GymData):
    if model is None:
        raise HTTPException(status_code=500, detail="Model is not loaded.")
    
    # Create DataFrame from input data
    input_df = pd.DataFrame([data.model_dump()])
    
    # Rename columns to match dataset if necessary
    input_df.rename(columns={
        "Weight": "Weight (kg)",
        "Height": "Height (m)",
        "Session_Duration": "Session_Duration (hours)",
        "Water_Intake": "Water_Intake (liters)",
        "Workout_Frequency": "Workout_Frequency (days/week)"
    }, inplace=True)
    
    try:
        prediction = model.predict(input_df)[0]
        return {"predicted_calories_burned": float(prediction)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction error: {str(e)}")

@app.get("/")
def read_root():
    return {"message": "Gym Calories Prediction API is running."}
