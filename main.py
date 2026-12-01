import os
import sys
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.utils import platform

if platform == 'android':
    from jnius import autoclass
    from android.run_on_ui_thread import run_on_ui_thread
    
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    WebView = autoclass('android.webkit.WebView')
    WebViewClient = autoclass('android.webkit.WebViewClient')
    LayoutParams = autoclass('android.view.ViewGroup$LayoutParams')
else:
    run_on_ui_thread = lambda func: func

class FuriaBrowserApp(App):
    def build(self):
        self.layout = BoxLayout(orientation='vertical')

        # Barra de Navegação
        nav_bar = BoxLayout(size_hint_y=None, height='50dp', padding=5, spacing=5)
        
        self.url_input = TextInput(
            text='furia://dashboard',
            multiline=False,
            size_hint_x=0.8,
            background_color=(0.12, 0.12, 0.14, 1),
            foreground_color=(1, 1, 1, 1),
            cursor_color=(0, 1, 0.53, 1)
        )
        self.url_input.bind(on_text_validate=self.navigate)

        btn_go = Button(
            text='IR', 
            size_hint_x=0.2,
            background_color=(0, 1, 0.53, 1),
            color=(0.07, 0.07, 0.08, 1),
            bold=True
        )
        btn_go.bind(on_release=self.navigate)

        nav_bar.add_widget(self.url_input)
        nav_bar.add_widget(btn_go)
        self.layout.add_widget(nav_bar)

        self.web_container = BoxLayout()
        self.layout.add_widget(self.web_container)

        if platform == 'android':
            self.init_webview()

        return self.layout

    @run_on_ui_thread
    def init_webview(self):
        activity = PythonActivity.mActivity
        self.webview = WebView(activity)
        
        settings = self.webview.getSettings()
        settings.setJavaScriptEnabled(True)
        settings.setDomStorageEnabled(True)
        
        self.webview.setWebViewClient(WebViewClient())
        
        layout_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT)
        activity.addContentView(self.webview, layout_params)
        
        self.load_dashboard()

    @run_on_ui_thread
    def navigate(self, instance):
        url = self.url_input.text.strip()
        if not url.startswith('http://') and not url.startswith('https://'):
            if url == 'furia://dashboard':
                self.load_dashboard()
                return
            url = f'https://www.google.com/search?q={url}'
        
        if platform == 'android':
            self.webview.loadUrl(url)

    @run_on_ui_thread
    def load_dashboard(self):
        dashboard_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                body {
                    background-color: #09090a;
                    color: #ffffff;
                    font-family: sans-serif;
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                    justify-content: center;
                    height: 100vh;
                    margin: 0;
                }
                h1 { color: #00ff88; text-transform: uppercase; margin-bottom: 30px; letter-spacing: 2px; }
                .shortcuts { display: flex; flex-direction: column; gap: 15px; width: 80%; }
                .card {
                    background-color: #121214;
                    border: 1px solid #00ff88;
                    padding: 15px;
                    border-radius: 8px;
                    color: #00ff88;
                    text-decoration: none;
                    text-align: center;
                    font-weight: bold;
                    font-size: 18px;
                }
            </style>
        </head>
        <body>
            <h1>FURIA</h1>
            <div class="shortcuts">
                <a href="https://www.google.com" class="card">Google</a>
                <a href="https://www.youtube.com" class="card">YouTube</a>
                <a href="https://github.com" class="card">GitHub</a>
            </div>
        </body>
        </html>
        """
        if platform == 'android':
            self.webview.loadDataWithBaseURL(None, dashboard_html, "text/html", "UTF-8", None)

if __name__ == '__main__':
    FuriaBrowserApp().run()
