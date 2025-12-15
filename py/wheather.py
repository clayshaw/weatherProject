import requests
import json
from parameter import  apiKey, format, returnType,city1WURLTable, ElementName
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
from time import sleep
from datetime import datetime
import time





class WeatherData:
    def __init__(self,isInit36H=False,isInit1W=True):
        #append todys zero time ex:"2025-12-09T00:00:00+08:00"
        self.AllCity36H = []
        self.AllCity1W = []
        if isInit36H:
            self.initAll36HWeatherData()
        if isInit1W:
            self.initAll1WWeatherData()
        print("Weather Data Initialized")

    def initAll36HWeatherData(self):
        # Fetch weather data from the API
        rawData = requests.get('https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-C0032-001', 
                            params={
                                    'Authorization': apiKey,
                                    'format': format
                                    },
                            verify=False
                            )
        # Parse the JSON response
        rawData = rawData.json()["records"]["location"]

        # Process the data for each location
        for location in rawData:
            locationData = {location["locationName"]: {}}
            # Extract weather elements
            for element in location["weatherElement"]:
                tmp =[]
                tmp.append(element["time"][0]["parameter"]["parameterName"])
                tmp.append(element["time"][1]["parameter"]["parameterName"])
                tmp.append(element["time"][2]["parameter"]["parameterName"])
                locationData[location["locationName"]][returnType[element["elementName"]]] = tmp
            self.AllCity36H.append(locationData)
        with open("allCity36H.json","w",encoding="utf-8") as f:
            json.dump(self.AllCity36H,f,ensure_ascii=False,indent=4)
    

    def initAll1WWeatherData(self):
        #這他媽下次看一定看不懂
        for city in city1WURLTable:
            rawData = requests.get('https://opendata.cwa.gov.tw/api/v1/rest/datastore/' + city1WURLTable[city], 
                                params={
                                        'Authorization': apiKey,
                                        'format': format,
                                        'ElementName' : ElementName
                                        },
                                verify=False
                                )
            rawData = rawData.json()["records"]["Locations"]
            cityName = rawData[0]["LocationsName"]
            rawData = rawData[0]["Location"]
            oneCityData = {cityName: []}
            for location in rawData:
                locationData = {location["LocationName"]: {}}
                for element in location["WeatherElement"]:
                    tmp =[]
                    for timeEntry in element["Time"]:
                        #list -> dict -> dict_values -> list -> get first value
                        tmp.append(list(timeEntry["ElementValue"][0].values())[0])
                    locationData[location["LocationName"]][element["ElementName"]] = tmp
                oneCityData[cityName].append(locationData)
            self.AllCity1W.append(oneCityData)
            sleep(0.5)  # To avoid hitting the API rate limit
        with open("allCity1W.json","w",encoding="utf-8") as f:
            json.dump(self.AllCity1W,f,ensure_ascii=False,indent=4)
                

    def updateZeroTime(self):
        self.todayZeroTime = datetime.now().strftime("%Y-%m-%d") + "T00:00:00+08:00"
    def getWeatherData(self,city=None,town=None,is36H=True):
        self.updateZeroTime()
        if is36H:
            if city is None:
                return {"Time":self.todayZeroTime,"Data":self.AllCity36H}
            for entry in self.AllCity36H:
                if city in entry:
                    return {"Time":self.todayZeroTime,city: entry[city]}
        else:
            if city is None:
                return {"Time":self.todayZeroTime,"Data":self.AllCity1W}
            for cityEntry in self.AllCity1W:
                if city in cityEntry:

                    if town is None:

                        return {"Time":self.todayZeroTime,city: cityEntry[city]}
                    else :
                        for townEntry in cityEntry[city]:

                            if town in townEntry:
                                return {"Time":self.todayZeroTime,town:townEntry[town]}
        
        return "No Data Found"
                


if __name__ == "__main__":
    we = WeatherData()
    print(we.getWeatherData(city='Taipei'))
    print(we.getWeatherData(city='Kaohsiung'))