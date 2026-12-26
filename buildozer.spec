[app]

# Display name of the app (shown under the launcher icon)
title = ساختمان من

# Package name and domain -> application id: ir.sakhtemanman.sakhtemanman
package.name = sakhtemanman
package.domain = ir.sakhtemanman

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf,json
source.exclude_dirs = tests,bin,.git,.github,.buildozer,__pycache__
source.exclude_patterns = *.pyc,*.pyo,buildozer.spec,README.md,requirements.txt

version = 0.1.0

# Kivy + Persian text shaping libraries
requirements = python3,kivy==2.3.1,arabic-reshaper,python-bidi

orientation = portrait
fullscreen = 0
icon.filename = %(source.dir)s/assets/icon.png

# Android platform
android.api = 33
android.minapi = 24
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = True
android.debug_artifact = apk

optimize_python = 2

[buildozer]

log_level = 2
warn_on_root = 1
