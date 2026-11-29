[app]
title = Saly Music App
package.name = salymusic
package.domain = org.saly
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 0.1
requirements = python3,kivy,discord.py,PyNaCl,yt-dlp,ffmpeg
android.accept_sdk_license = True
android.build_tools_version = 34.0.0
android.permissions = INTERNET

[buildozer]
log_level = 2
warn_on_root = 1