# data_service.py
import requests
from bs4 import BeautifulSoup
import re

def get_prayer_times_for_simferopol():
    """
    Simferopol için namaz vakitlerini web sayfasından çeker.
    """
    url = "https://qmdi.ru/qt/"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, "html.parser")
            prayer_times = {}
            vakit_adlari = ["Утр.", "Вос.", "Обед.", "Пол.", "Веч.", "Ноч."]
            all_text = soup.get_text()

            for vakit in vakit_adlari:
                if vakit in all_text:
                    start_index = all_text.find(vakit)
                    if start_index != -1:
                        end_index = start_index + len(vakit) + 10
                        snippet = all_text[start_index:end_index]
                        
                        import re
                        time_match = re.search(r'\d{1,2}:\d{2}', snippet)
                        if time_match:
                            prayer_times[vakit] = time_match.group(0)
            
            return prayer_times
        else:
            return None

    except requests.exceptions.RequestException:
        return None