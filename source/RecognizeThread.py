from threading import Thread
import time
from queue import Queue
import speech_recognition
import constants
from speech_recognition import UnknownValueError
from speech_recognition import RequestError

class RecognizeThread(Thread):
    def __init__(self, speech_recognizer):
        super(RecognizeThread, self).__init__()
        self.recognizer = speech_recognition.Recognizer()
        self.audio_queue = Queue()
        self.running = True
        self.daemon = True
        self.start()

    def run(self):
        while self.running:
            if not self.audio_queue.empty():
                audio = self.audio_queue.get()
                if audio is None:
                    break

                try:
                    audio_to_text = self.recognizer.recognize_google(audio, language="de-DE")
                    print("Erkannter Text: " + audio_to_text)

                    for name in constants.NAMES:
                        if audio_to_text.lower() == name:
                            print("Stell deine Frage...")
                            self.respond_to_question(self.speech_recognizer.listen_for_audio())
                
                except speech_recognition.UnknownValueError:
                    print("Google Speech Recognition konnte die Audioeingabe nicht verstehen")
                except speech_recognition.RequestError as e:
                    print(f"Fehler bei der Spracherkennung: {e}")
                
                self.audio_queue.task_done()
    

    def stop(self):
        self.running = False
    
    def listen(self):
        with speech_recognition.Microphone() as source:
            try:
                while self.running:
                    audio = self.recognizer.listen(source)
                    self.audio_queue.put(audio)
            except KeyboardInterrupt:
                pass
    
    def respond_to_question(self, audio_file):
        """
        Function wich respond to given question from function before using ChatGPT
        param audio_file: audio file
        """
        question = self.speech_recognizer.convert_speech_to_text(audio_file)
        print(f'Deine Frage: {question}')

        print(f"Deine Frage: {question}")