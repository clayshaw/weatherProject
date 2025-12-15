from flask import Flask,request
from flask_cors import CORS
from wheather import WeatherData

app = Flask(__name__)
CORS(app)
we = WeatherData()

@app.route("/api/wheather", methods=["POST"])
def get_data():
    requestData = request.get_json()
    city = requestData.get("city")
    town = requestData.get("town")
    is36H = requestData.get("is36H")
    print(f"Received request for city: {city}, town: {town}, is36H: {is36H}")
    return we.getWeatherData(city, town, is36H)

if __name__ == '__main__':
    print(r"""
                        _oo0oo_
                       o8888888o
                       88" . "88
                       (| -_- |)
                       0\  =  /0
                     ___/`---'\___
                   .' \\|     |// '.
                  / \\|||  :  |||// \
                 / _||||| -:- |||||- \
                |   | \\\  - /// |    |
                | \_|  ''\---/''  |_/ |
                \  .-\__  '-'  ___/-. /
              ___'. .'  /--.--\  `. .'___
           ."" '<  `.___\_<|>_/___.' >' "".
          | | :  `- \`.;`\ _ /`;.`/ - ` : | |
          \  \ `_.   \_ __\ /__ _/   .-` /  /
      =====`-.____`.___ \_____/___.-`___.-'=====
                        `=---='
      ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

            佛祖保佑       永不宕机     永无BUG
    """)
    
    app.run(debug=True)