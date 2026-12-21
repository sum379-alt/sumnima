"""API key, file paths and settings."""
import os
import sys

# Works both as .py and as .exe
if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "stations.db")

# OpenStreetMap search service: no account or key needed
API_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "StudentGasFinder/1.0 (university exam project)"
TIMEOUT = 10

# Cities (si) in each province
NAMES = {
    "Gyeonggi": "Seongnam Suwon Goyang Yongin Bucheon Ansan Anyang Namyangju "
                "Hwaseong Pyeongtaek Uijeongbu Siheung Paju Gimpo Gwangmyeong "
                "Gwangju Gunpo Icheon Osan Hanam Yangju Guri Anseong Pocheon "
                "Uiwang Yeoju Dongducheon Gwacheon",
    "Gangwon": "Chuncheon Wonju Gangneung Donghae Taebaek Sokcho Samcheok",
    "North Chungcheong": "Cheongju Chungju Jecheon",
    "South Chungcheong": "Cheonan Gongju Boryeong Asan Seosan Nonsan Gyeryong Dangjin",
    "North Jeolla": "Jeonju Gunsan Iksan Jeongeup Namwon Gimje",
    "South Jeolla": "Mokpo Yeosu Suncheon Naju Gwangyang",
    "North Gyeongsang": "Pohang Gyeongju Gimcheon Andong Gumi Yeongju "
                        "Yeongcheon Sangju Mungyeong Gyeongsan",
    "South Gyeongsang": "Changwon Jinju Tongyeong Sacheon Gimhae Miryang Geoje Yangsan",
    "Jeju": "Jeju Seogwipo",
}
SEOUL = ("Gangnam Gangdong Gangbuk Gangseo Gwanak Gwangjin Guro Geumcheon Nowon "
         "Dobong Dongdaemun Dongjak Mapo Seodaemun Seocho Seongdong Seongbuk "
         "Songpa Yangcheon Yeongdeungpo Yongsan Eunpyeong Jongno Jung Jungnang")

PROVINCES = {province: {city: city + ", " + province for city in cities.split()}
             for province, cities in NAMES.items()}
PROVINCES["Gyeonggi"]["Seongnam"] = "Seongnam"
PROVINCES["Seoul"] = {d: d + "-gu, Seoul" for d in SEOUL.split()}
for metro in ["Busan", "Daegu", "Incheon", "Daejeon", "Ulsan", "Sejong"]:
    PROVINCES[metro] = {metro: metro}
PROVINCES["Gwangju Metro"] = {"Gwangju Metro": "Gwangju Metropolitan City"}
REGIONS = {city: words for cities in PROVINCES.values()
           for city, words in cities.items()}
FUELS = {"Gasoline": "B027", "Diesel": "D047", "LPG": "K015"}
