from kivy.app import App
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.clock import Clock
import threading
from voxi import Voxi # Importiert deine angepasste Voxi-Klasse

class VoxiMobileApp(App):
    def build(self):
        self.voxi = Voxi()
        
        layout = BoxLayout(orientation='vertical', padding=30, spacing=20)
        self.status_label = Label(
            text="Drück den Button und sprich einen Befehl - oder sag 'Hey Voxi' davor",
            font_size='20sp',
        )
        
        btn = Button(text="Voxi aktivieren", size_hint=(1, 0.4), background_color=(0.2, 0.6, 1, 1))
        btn.bind(on_release=self.start_voxi)
        
        layout.add_widget(self.status_label)
        layout.add_widget(btn)
        return layout

    def start_voxi(self, instance):
        # Startet deine Logik in einem Hintergrund-Thread
        threading.Thread(target=self.voxi_run_loop, daemon=True).start()

    def voxi_run_loop(self):
        # Hier rufen wir deine Logik auf
        self.update_status("Höre zu...")
        self.voxi.check_for_hey_voxi(self.update_status)

    def update_status(self, text):
        # Text sicher im Hauptfenster anzeigen
        Clock.schedule_once(lambda dt: setattr(self.status_label, 'text', text))

if __name__ == '__main__':
    VoxiMobileApp().run()