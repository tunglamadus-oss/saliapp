# main.py
# App Xả Nhạc Discord (Có giao diện nhập liệu)
# Yêu cầu thư viện trong buildozer.spec: python3, kivy, discord.py, PyNaCl, yt-dlp, ffmpeg

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
from kivy.core.window import Window
import discord
import yt_dlp
import asyncio
import threading

# Đổi màu nền thành màu tối
Window.clearcolor = (0.1, 0.1, 0.1, 1)

class MusicApp(App):
    def build(self):
        self.title = "Saly Music Tool"
        self.bot = None
        self.loop = asyncio.new_event_loop()
        
        # Khởi chạy vòng lặp asyncio ngầm cho Discord
        threading.Thread(target=self.start_loop, daemon=True).start()

        # Giao diện chính
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)

        # Tiêu đề
        layout.add_widget(Label(text="DISCORD MUSIC XẢ NHẠC", size_hint=(1, 0.1), color=(0, 1, 0, 1), bold=True))

        # Ô nhập Token
        layout.add_widget(Label(text="1. Nhập Token Discord:", size_hint=(1, 0.05), color=(0.8, 0.8, 0.8, 1)))
        self.token_input = TextInput(hint_text="Dán token bot...", multiline=False, size_hint=(1, 0.1), password=True)
        layout.add_widget(self.token_input)

        # Ô nhập Guild ID
        layout.add_widget(Label(text="2. Nhập Server ID (Guild):", size_hint=(1, 0.05), color=(0.8, 0.8, 0.8, 1)))
        self.guild_input = TextInput(hint_text="VD: 123456789012345678", multiline=False, size_hint=(1, 0.1))
        layout.add_widget(self.guild_input)

        # Ô nhập Voice ID
        layout.add_widget(Label(text="3. Nhập Voice ID (Kênh thoại):", size_hint=(1, 0.05), color=(0.8, 0.8, 0.8, 1)))
        self.voice_input = TextInput(hint_text="VD: 123456789012345678", multiline=False, size_hint=(1, 0.1))
        layout.add_widget(self.voice_input)

        # Ô nhập Link Nhạc
        layout.add_widget(Label(text="4. Nhập Link Nhạc (YouTube):", size_hint=(1, 0.05), color=(0.8, 0.8, 0.8, 1)))
        self.music_input = TextInput(hint_text="https://youtube.com/...", multiline=False, size_hint=(1, 0.1))
        layout.add_widget(self.music_input)

        # Nút bắt đầu
        btn_start = Button(text="BẮT ĐẦU XẢ NHẠC", size_hint=(1, 0.15), background_color=(0, 0.5, 0, 1))
        btn_start.bind(on_press=self.start_music)
        layout.add_widget(btn_start)

        # Nút dừng
        btn_stop = Button(text="DỪNG LẠI", size_hint=(1, 0.1), background_color=(0.6, 0, 0, 1))
        btn_stop.bind(on_press=self.stop_music)
        layout.add_widget(btn_stop)

        # Bảng Log (Hiển thị trạng thái)
        self.log_label = Label(text="> Sẵn sàng...", size_hint=(1, 0.2), color=(0, 1, 0, 1), halign="left", valign="top")
        self.log_label.bind(size=self.log_label.setter('text_size'))
        layout.add_widget(self.log_label)

        return layout

    def start_loop(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()

    def log(self, text):
        # Cập nhật chữ trên giao diện từ thread khác
        Clock.schedule_once(lambda dt: self.update_log_text(text))

    def update_log_text(self, text):
        self.log_label.text += f"\n> {text}"

    def start_music(self, instance):
        token = self.token_input.text.strip()
        guild_id = self.guild_input.text.strip()
        voice_id = self.voice_input.text.strip()
        music_url = self.music_input.text.strip()

        if not all([token, guild_id, voice_id, music_url]):
            self.log("Vui lòng nhập đủ 4 thông tin trên!")
            return

        self.log("Đang kết nối tới Discord...")
        
        # Chạy Bot Discord trong vòng lặp asyncio
        asyncio.run_coroutine_threadsafe(self.run_discord_bot(token, int(guild_id), int(voice_id), music_url), self.loop)

    async def run_discord_bot(self, token, guild_id, voice_id, music_url):
        intents = discord.Intents.default()
        intents.voice_states = True
        intents.guilds = True
        client = discord.Client(intents=intents)

        @client.event
        async def on_ready():
            self.log(f"Đã đăng nhập: {client.user.name}")
            guild = client.get_guild(guild_id)
            if not guild:
                self.log("Lỗi: Không tìm thấy Server!")
                return
            
            channel = guild.get_channel(voice_id)
            if not channel:
                self.log("Lỗi: Không tìm thấy Kênh Thoại!")
                return

            try:
                vc = await channel.connect()
                self.log(f"Đã vào room: {channel.name}")

                # Lấy link nhạc
                ydl_opts = {'format': 'bestaudio', 'noplaylist': True}
                loop = asyncio.get_event_loop()
                info = await loop.run_in_executor(None, lambda: yt_dlp.YoutubeDL(ydl_opts).extract_info(music_url, download=False))
                
                url = info['url']
                title = info.get('title')
                self.log(f"Đang phát: {title}")

                # Cài đặt âm thanh (To, Bass, Vocal)
                ffmpeg_options = {
                    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
                    'options': '-vn -filter:a "volume=3.0, bass=g=10, equalizer=f=1000:t=q:w=1:g=5"'
                }
                
                source = discord.FFmpegPCMAudio(url, **ffmpeg_options)
                vc.play(source)
                self.log("Bắt đầu xả nhạc!")
            except Exception as e:
                self.log(f"Lỗi phát nhạc: {e}")

        self.bot = client
        try:
            await client.start(token)
        except Exception as e:
            self.log(f"Lỗi Token: {e}")

    def stop_music(self, instance):
        if self.bot:
            asyncio.run_coroutine_threadsafe(self.bot.close(), self.loop)
            self.log("Đã dừng Bot và thoát Voice.")
        else:
            self.log("Bot chưa chạy!")

if __name__ == "__main__":
    MusicApp().run()
