from flask import Flask, render_template, request
import pickle

app = Flask(__name__)

model = pickle.load(open("model.pkl", "rb"))

# per 100g/ml OR per piece
food_data = {
    "rice": {"cal": 130, "carb": 28, "protein": 2.7},
    "roti": {"cal": 120, "carb": 20, "protein": 3},
    "chapati": {"cal": 120, "carb": 20, "protein": 3},
    "paneer": {"cal": 265, "carb": 1, "protein": 18},
    "milk": {"cal": 60, "carb": 5, "protein": 3},
    "egg": {"cal": 70, "carb": 1, "protein": 6},
    "apple": {"cal": 52, "carb": 14, "protein": 0.3},
    "banana": {"cal": 89, "carb": 23, "protein": 1.1},
    "pizza": {"cal": 285, "carb": 36, "protein": 12},
    "burger": {"cal": 295, "carb": 30, "protein": 17},
    "dal": {"cal": 180, "carb": 30, "protein": 9},
    "idli": {"cal": 58, "carb": 12, "protein": 2},
    "dosa": {"cal": 168, "carb": 30, "protein": 4},
    "poha": {"cal": 130, "carb": 23, "protein": 2},
    "upma": {"cal": 150, "carb": 26, "protein": 3},
    "maggi": {"cal": 350, "carb": 50, "protein": 7},
    "chicken": {"cal": 239, "carb": 0, "protein": 27},
    "fish": {"cal": 206, "carb": 0, "protein": 22},
    "bread": {"cal": 80, "carb": 15, "protein": 3},
    "butter": {"cal": 102, "carb": 0, "protein": 0},
    "cheese": {"cal": 402, "carb": 1, "protein": 25}
}

@app.route("/")
def home():
    return render_template("index.html")

# 🔥 ML + BMI
@app.route("/predict", methods=["POST"])
def predict():
    weight = float(request.form["weight"])
    height = float(request.form["height"])
    gender = request.form["gender"]

    gender_val = 1 if gender == "M" else 0
    calories_needed = model.predict([[weight, height, gender_val]])[0]

    height_m = height / 100
    bmi = weight / (height_m ** 2)

    if bmi < 18.5:
        bmi_status = "Underweight"
    elif bmi < 25:
        bmi_status = "Normal"
    else:
        bmi_status = "Overweight"

    carbs = calories_needed * 0.5 / 4
    protein = calories_needed * 0.2 / 4

    return render_template("index.html",
                           calories=round(calories_needed, 2),
                           carbs=round(carbs, 2),
                           protein=round(protein, 2),
                           bmi=round(bmi, 2),
                           bmi_status=bmi_status)

# 🍽️ FOOD DIET PLANNER
@app.route("/food", methods=["POST"])
def food():
    foods = request.form.getlist("food[]")
    quantities = request.form.getlist("qty[]")
    units = request.form.getlist("unit[]")

    total_cal = 0
    total_carb = 0
    total_protein = 0

    food_list = []

    for i in range(len(foods)):
        item = foods[i].lower().strip()
        qty = float(quantities[i]) if quantities[i] else 0
        unit = units[i]

        if item in food_data:
            base = food_data[item]

            if unit == "g" or unit == "ml":
                factor = qty / 100
            else:
                factor = qty

            cal = base["cal"] * factor
            carb = base["carb"] * factor
            protein = base["protein"] * factor

            total_cal += cal
            total_carb += carb
            total_protein += protein

            food_list.append((item, qty, unit,
                              round(cal,2),
                              round(carb,2),
                              round(protein,2)))

    return render_template("index.html",
                           food_total=round(total_cal,2),
                           total_carb=round(total_carb,2),
                           total_protein=round(total_protein,2),
                           food_list=food_list)

if __name__ == "__main__":
    app.run(debug=True)