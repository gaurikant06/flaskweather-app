import requests
from flask import Flask, render_template, request, redirect, url_for,flash
import pandas as pd
import os
import re
from datetime import datetime
app = Flask(__name__)
app.secret_key = "secret123"




@app.route('/')
def SignIn_1():
    
    return render_template("SignIn_1.html")

@app.route('/signin', methods=['POST'])
def signin():
    first_name = request.form.get('firstName')
    surname = request.form.get('surname')
    age = request.form.get('age')       
    email = request.form.get('email')
    password = request.form.get('password')

    if not is_strong_password(password):
        return redirect(url_for('SignIn_1'))
                

    df = pd.DataFrame({
        "FirstName": [first_name],
        "Surname": [surname],
        "Age": [age],
        "Email": [email],
        "Password": [password]
    })
    
    
    file_name = 'Login_Data.csv'

    if os.path.exists(file_name):
        df.to_csv(file_name, mode='a', header=False, index=False)
    else:
        df.to_csv(file_name, index=False)

    return redirect(url_for('login_page'))

# password set karyla ha function vaprlay greater then 8 
def is_strong_password(password):
    pattern = r'^(?=.*[A-Z])(?=.*[a-z])(?=.*[\d])(?=.*[@$!#*?&%]).{8,}$'
    return re.match(pattern,password)


@app.route('/login_page')
def login_page():
    return render_template('Login_2.html')

@app.route('/login', methods=['POST'])
def login():
    email = request.form.get("email")
    password = request.form.get("password")

    file_name = 'Login_Data.csv'

    # Jar koni Sigin kyla nasyl tya sathi
    if not os.path.exists(file_name):
        return "No users found. Please Sign In first."

    df = pd.read_csv(file_name)

    df.columns = df.columns.str.strip()
    df["Email"] = df["Email"].astype(str).str.strip()
    df["Password"] = df["Password"].astype(str).str.strip()

    
    user = df [(df["Email"] == email) & (df["Password"] == password)]
    
    if not user.empty:
        # Login successful
        return redirect(url_for('weather_display'))
    else:
        # Login Failed
        flash("❌ Invalid Email or Password")
        return redirect(url_for('login_page'))
      
   

def get_weather(city):
    API_KEY = "df7a314e5b7a8b243a145da2847f35cc"
    URL = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    response = requests.get(URL)
    return response.json()

@app.route('/weather_display', methods = ["GET","POST"])
def weather_display():
    weather = None
    error = None
    if request.method == "POST":
        city = request.form["city"]
        data = get_weather(city)

        if data and str(data.get("cod")) == "200":
            weather = {
                "temp": data['main'] ['temp'],
                "humidity": data['main']['humidity'], 
                "wind_speed": data['wind']['speed']                            
            }
        else:
            error = " City not found"
    
    return render_template("practical.html", weather=weather)

def get_hourly_forecast(city):
    API_KEY = "df7a314e5b7a8b243a145da2847f35cc"
    URL = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"
    response = requests.get(URL)
    data = response.json()


    hourly = []


    if str(data.get("cod")) == "200":
        for i in range(8):
            item = data['list'][i]
            dt = datetime.strptime(item['dt_txt'], "%Y-%m-%d %H:%M:%S")


            hourly.append({
                            "show_time": dt.strftime("%I %p"),
                            "low": round(item['main']['temp_min']),
                            "high": round(item['main']['temp_max']),
                            "precip": int(item.get('pop', 0) * 100),
                            "icon": item['weather'][0]['icon']
                            })


    return hourly

@app.route("/forecast_page", methods=["GET", "POST"])
def forecast_page():
    hourly = None
    error = None


    if request.method == "POST":
        city = request.form["city"]
        hourly = get_hourly_forecast(city)


        if not hourly:
            error = "City not found"


    return render_template("Show_Forecast.html",hourly=hourly, error=error)

if __name__ == '__main__':
    app.run(debug = True, port=8000)
