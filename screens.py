# screens.py
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.gridlayout import GridLayout
from kivy.uix.spinner import Spinner
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.storage.jsonstore import JsonStore # JsonStore'u import ediyoruz
from i18n import translations, current_lang
from data_service import get_prayer_times_for_simferopol
import datetime
import re

class MainScreen(BoxLayout):
    def __init__(self, **kwargs):
        super(MainScreen, self).__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = 10
        self.spacing = 10
        self.prayer_times = {}

        # JsonStore'u başlatıyoruz
        self.store = JsonStore('app_settings.json')
        global current_lang
        
        # Yerel dosyada dil ayarı varsa yükle
        if self.store.exists('settings'):
            stored_lang = self.store.get('settings')['language']
            if stored_lang in translations:
                current_lang = stored_lang

        # Arka plan rengini belirleyelim
        with self.canvas.before:
            Color(0.15, 0.15, 0.15, 1) # Koyu gri renk
            self.rect = Rectangle(size=self.size, pos=self.pos)
            self.bind(size=self.update_rect, pos=self.update_rect)

        # Üst dil seçici çubuğu
        top_bar = BoxLayout(orientation='horizontal', size_hint_y=0.1, padding=(0,0,10,0))
        
        # Başlık ve dil seçiciyi aynı satıra koyalım
        self.header_label = Label(text=translations[current_lang]['app_title'], font_size='32sp', size_hint_x=0.8, color=(1, 1, 1, 1))
        
        language_names = [translations[lang]['name'] for lang in translations]
        
        self.language_spinner = Spinner(
            text=translations[current_lang]['name'],
            values=language_names,
            size_hint_x=0.2,
            background_color=(0.3, 0.3, 0.3, 1),
            color=(1, 1, 1, 1)
        )
        self.language_spinner.bind(text=self.update_language)
        
        top_bar.add_widget(self.header_label)
        top_bar.add_widget(self.language_spinner)
        self.add_widget(top_bar)
        
        # Tarih etiketi
        self.date_label = Label(text=datetime.date.today().strftime('%d %B %Y'), 
                                font_size='20sp', color=(0.8, 0.8, 0.8, 1), size_hint_y=0.1)
        self.add_widget(self.date_label)

        # Namaz vakitlerini göstereceğimiz düzen
        self.grid_layout = GridLayout(cols=1, padding=10, spacing=10, size_hint_y=0.7)
        self.vakit_labels = {}
        self.create_vakit_labels()
        self.add_widget(self.grid_layout)
        
        # Countdown etiketi
        self.countdown_label = Label(text="", font_size='20sp', color=(1, 0.8, 0, 1), size_hint_y=0.1)
        self.add_widget(self.countdown_label)
        
        Clock.schedule_once(self.fetch_data)
        Clock.schedule_interval(self.update_countdown, 1)

    def update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

    def update_language(self, instance, value):
        global current_lang
        
        selected_lang_name = value
        for lang_code, lang_data in translations.items():
            if lang_data['name'] == selected_lang_name:
                current_lang = lang_code
                break
        
        # Dil ayarını yerel dosyaya kaydet
        self.store.put('settings', language=current_lang)

        self.reload_ui()

    def reload_ui(self):
        self.header_label.text = translations[current_lang]['app_title']
        
        self.grid_layout.clear_widgets()
        self.create_vakit_labels()
        
        if hasattr(self, 'last_vakitler'):
            self.update_labels(self.last_vakitler)
        self.update_countdown(0)

    def create_vakit_labels(self):
        self.vakit_labels = {}
        for vakit_rusca in ["Утр.", "Вос.", "Обед.", "Пол.", "Веч.", "Ноч."]:
            vakit_tr = translations[current_lang]['vakit_names'][vakit_rusca]
            
            vakit_row = BoxLayout(orientation='horizontal', padding=10, spacing=10)
            
            with vakit_row.canvas.before:
                Color(0.2, 0.2, 0.2, 1)
                Rectangle(size=vakit_row.size, pos=vakit_row.pos)
            
            vakit_adi = Label(text=f'{vakit_tr} :', font_size='24sp', size_hint_x=0.5, color=(1, 1, 1, 1))
            vakit_saati = Label(text='--:--', font_size='24sp', size_hint_x=0.5, color=(1, 0.8, 0, 1))
            
            vakit_row.add_widget(vakit_adi)
            vakit_row.add_widget(vakit_saati)
            
            self.grid_layout.add_widget(vakit_row)
            self.vakit_labels[vakit_rusca] = (vakit_adi, vakit_saati)

    def fetch_data(self, dt):
        self.prayer_times = get_prayer_times_for_simferopol()
        if self.prayer_times:
            self.last_vakitler = self.prayer_times
            self.update_labels(self.prayer_times)
        else:
            self.show_error()

    def update_labels(self, vakitler):
        current_time = datetime.datetime.now().time()
        highlighted_vakit_name = None

        prayer_times_today = []
        for vakit_rusca, saat_str in vakitler.items():
            h, m = map(int, saat_str.split(':'))
            prayer_time_obj = datetime.time(h, m)
            prayer_times_today.append((vakit_rusca, prayer_time_obj))

        highlighted_vakit = None
        for i in range(len(prayer_times_today)):
            vakit_rusca, prayer_time_obj = prayer_times_today[i]
            if current_time >= prayer_time_obj:
                highlighted_vakit = vakit_rusca
            else:
                break
        
        for vakit_rusca, saat in vakitler.items():
            vakit_adi, vakit_saati = self.vakit_labels[vakit_rusca]
            vakit_saati.text = saat
            if vakit_rusca == highlighted_vakit:
                vakit_adi.color = (1, 0, 0, 1)
                vakit_saati.color = (1, 0, 0, 1)
            else:
                vakit_adi.color = (1, 1, 1, 1)
                vakit_saati.color = (1, 0.8, 0, 1)

    def update_countdown(self, dt):
        if not self.prayer_times:
            return

        now = datetime.datetime.now()
        prayer_times_today = []
        for vakit_rusca, saat_str in self.prayer_times.items():
            h, m = map(int, saat_str.split(':'))
            prayer_times_today.append((vakit_rusca, datetime.datetime(now.year, now.month, now.day, h, m)))

        next_prayer_time = None
        next_vakit_name = None

        for vakit_rusca, vakit_datetime in prayer_times_today:
            if vakit_datetime > now:
                next_prayer_time = vakit_datetime
                next_vakit_name = translations[current_lang]['vakit_names'][vakit_rusca]
                break

        if next_prayer_time is None:
            tomorrow = now + datetime.timedelta(days=1)
            first_vakit = prayer_times_today[0]
            next_prayer_time = datetime.datetime(tomorrow.year, tomorrow.month, tomorrow.day, first_vakit[1].hour, first_vakit[1].minute)
            next_vakit_name = translations[current_lang]['vakit_names'][first_vakit[0]]
            
        time_left = next_prayer_time - now
        
        if now.hour == 0 and now.minute == 0 and now.second < 10:
            Clock.schedule_once(self.fetch_data, 10)

        total_seconds = int(time_left.total_seconds())
        if total_seconds > 0:
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            seconds = total_seconds % 60
            countdown_text = translations[current_lang]['countdown_text'].format(next_vakit=next_vakit_name)
            self.countdown_label.text = f"{countdown_text}{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            self.countdown_label.text = translations[current_lang]['error_text']

    def show_error(self):
        for vakit_rusca in self.vakit_labels.keys():
            vakit_adi, vakit_saati = self.vakit_labels[vakit_rusca]
            vakit_saati.text = translations[current_lang]['error_text']
            vakit_saati.color = (1, 0, 0, 1)