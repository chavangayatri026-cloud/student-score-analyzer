import pandas as pd
from sklearn.linear_model import LinearRegression
import pickle

data = pd.read_csv("dataset.csv")

data['gender'] = data['gender'].map({'M': 1, 'F': 0})

X = data[['weight', 'height', 'gender']]
y = data['calories_needed']

model = LinearRegression()
model.fit(X, y)

pickle.dump(model, open("model.pkl", "wb"))

print("Model trained!")