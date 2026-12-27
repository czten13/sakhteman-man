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

# Kivy + Persian text shaping libraries.
# Kivy 2.3.2 is the version p4a's recipe defaults to (tested with current NDK).
requirements = python3,kivy==2.3.2,arabic-reshaper,python-bidi

# Use p4a's develop branch: p4a master (the default in Buildozer 1.6.0) is
# broken for default builds since Aug 2026 (kivy/python-for-android#3364,
# #3411: e.g. "cannot import name 'capture_logging'" on the second arch).
# develop contains the fix.
p4a.branch = develop

orientation = portrait
fullscreen = 0
icon.filename = %(source.dir)s/assets/icon.png

# Android platform.
# Uses Java 17 (set up by the CI workflow) and API 33 (p4a-compatible).
android.api = 33
android.minapi = 24
android.archs = arm64-v8a, armeabi-v7a
# Accept SDK licenses automatically while buildozer calls sdkmanager.
android.accept_sdk_license = True
android.allow_backup = True
android.debug_artifact = apk
# NOTE: build-tools are pinned in GitHub Actions (see build-apk.yml), because
# Buildozer 1.6.0 always requests the latest build-tools from sdkmanager; that
# is currently a pre-release (38.0.0-rc1) whose id gets normalized to
# "38.0.0rc1" (invalid), leaving the SDK without `aidl` and failing the build
# with "Aidl not found" (kivy/buildozer#2067). The workflow pre-installs the
# stable build-tools 37.0.0 (which includes aidl) before running buildozer.

optimize_python = 2

[buildozer]

# 1 = INFO (keeps CI logs compact; use 2 for debugging locally)
log_level = 1
warn_on_root = 1
