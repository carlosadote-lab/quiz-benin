[app]

# (str) Title of your application
title = Quiz Bénin Premium

# (str) Package name
package.name = quizbenin

# (str) Package domain (needed for android/ios packaging)
package.domain = org.carlosadote

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,json,ttf

# (str) Application versioning
version = 4.0

# (list) Application requirements
# Versions figées volontairement : ce sont les versions les plus fiables et
# les plus testées avec Buildozer/python-for-android à ce jour. Une version
# "kivy" ou "Cython" non figée est la cause la plus fréquente d'échec de build.
requirements = python3,kivy==2.3.1

# (str) Presplash of the application
#presplash.filename = %(source.dir)s/data/presplash.png

# (str) Icon of the application
#icon.filename = %(source.dir)s/data/icon.png

# (str) Supported orientation (one of landscape, sensorLandscape, portrait or all)
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (list) Permissions
#android.permissions = INTERNET

# (int) Target Android API, should be as high as possible.
android.api = 34

# (int) Minimum API your APK / AAB will support.
android.minapi = 21

# (str) Android NDK version to use
android.ndk = 25b

# (bool) Use --private data storage (True) or --dir public storage (False)
#android.private_storage = True

# (bool) Automatically accept SDK license agreements (needed for non-interactive
# environments like Google Colab, otherwise the build will hang waiting for input)
android.accept_sdk_license = True

# (str) The Android arch to build for
# Une seule architecture pour ce premier test : compilation 2x plus rapide et
# moins de surface d'erreur possible. arm64-v8a couvre la quasi-totalité des
# téléphones Android vendus depuis 2019. Tu pourras ajouter armeabi-v7a plus
# tard si besoin de compatibilité avec de très vieux appareils.
android.archs = arm64-v8a

# (bool) enables Android auto backup feature (Android API >=23)
android.allow_backup = True

# (int) Android logcat filters to use
android.logcat_filters = *:S python:D

# (str) The format used to package the app for release mode (aab or apk).
android.release_artifact = aab

# (str) The format used to package the app for debug mode (apk or aar).
android.debug_artifact = apk

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 1
