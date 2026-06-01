import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.config import Config
import os 
os.environ['KIVY_GL_BACKEND'] = 'angle_sdl2'

class MyWidget(BoxLayout):
    def conf_selec(self):
        """
        Método simples para incremento do valor mostrado no label
        """
        self.ids['Result'].text = 'RESULTADO ==>  FUNCIONANDO' 

class BasicApp(App):
    def build(self):
        """
        Método para construção do aplicativo com base no widget criado
        """
        return MyWidget()
 
if __name__ == '__main__':
    Config.set('graphics','resizable',True)
    BasicApp().run()
