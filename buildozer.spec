[app]

# (str) Title of your application
title = Omok Advanced

# (str) Package name
package.name = omok_advanced

# (str) Package domain (usually com.yourname)
package.domain = com.gemini.omok

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,wav,json,ttf

# (list) List of inclusions using pattern matching
source.include_patterns = assets/*,assets/bgm/*,assets/sfx/*,src/*

# (list) Source files to exclude
source.exclude_exts = spec,exe
source.exclude_dirs = build,dist,bin,Obsidian,__pycache__,.buildozer

# (str) Application versioning (method 1)
version = 1.0.0

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,pygame

# (str) Presplash of the application
#presplash.filename = %(source.dir)s/assets/icon.png

# (str) Icon of the application
#icon.filename = %(source.dir)s/assets/icon.png

# (str) Supported orientations (landscape, portrait or all)
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (list) Permissions
android.permissions = INTERNET, ACCESS_NETWORK_STATE

# (int) Android API to use
android.api = 33

# (int) Minimum API your APK will support
android.minapi = 21

# (list) Target Android architectures (both arm64 & arm32 for max compatibility)
android.archs = arm64-v8a, armeabi-v7a

# (bool) allow_backup
android.allow_backup = True

# (str) Android NDK version to use
#android.ndk = 25b

# (str) Android SDK directory (if empty, it will be automatically downloaded)
#android.sdk_path =

# (str) Android NDK directory (if empty, it will be automatically downloaded)
#android.ndk_path =

# (list) Android entry point, default is to use start.py
#android.entrypoint = main.py

# (list) List of Java .jar files to add to the libs dir
#android.add_jars = foo.jar

# (list) List of Java files to add to the android project (can be python-wrapped)
#android.add_src =

# (list) Android AAR archives to add
#android.add_aars =

# (str) python-for-android branch to use, defaults to master
#p4a.branch = master

# (list) python-for-android whitelist
#p4a.whitelist =

# (str) The directory in which buildozer will look for its own data
# (tokens, cache, etc.)
#build_dir = ./.buildozer

# (str) The directory in which buildozer will store the finished packages
bin_dir = ./bin

# [buildozer]
# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 1
