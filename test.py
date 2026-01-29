from kivy.app import App
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
import threading

class VoxiApp(App):
    def build(self):
        layout = BoxLayout(orientation='vertical', padding=20)
        self.label = Label(text="Voxi Windows Test")
        btn = Button(text="Test Starten", size_hint=(1, 0.2))
        btn.bind(on_release=self.start_logic)
        
        layout.add_widget(self.label)
        layout.add_widget(btn)
        return layout

    def start_logic(self, instance):
        # Hier starten wir deinen alten Code in einem Thread
        threading.Thread(target=self.run_voxi).start()

    def run_voxi(self):
        self.label.text = "Ich höre dir zu..."
        # Hier fügst du später deinen SpeechRecognition Code ein
        print("Voxi ist aktiv") 

if __name__ == '__main__':
    VoxiApp().run()