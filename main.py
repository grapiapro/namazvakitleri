# main.py
from kivy.app import App
from screens import MainScreen

class NamazApp(App):
    def build(self):
        self.title = "Simferopol Namaz Vakitleri"
        return MainScreen()

if __name__ == '__main__':
    NamazApp().run()