import os
import joblib

model_path = os.path.join(os.path.dirname(__file__), 'price_predictor.pkl')
model = joblib.load(model_path)

def predict_price(title):
    try:
        prediction = model.predict([title])[0]
        return round(prediction, 2)
    except Exception as e:
        print(f"Prediction error: {e}")
        return None
