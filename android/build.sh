#!/usr/bin/env bash
# Compila rogdeck.apk. Requiere JDK, aapt, dx, zipalign, apksigner y android.jar
set -euo pipefail
cd "$(dirname "$0")"
JAR=${ANDROID_JAR:-/usr/lib/android-sdk/platforms/android-23/android.jar}
KEY=${KEYSTORE:-$HOME/.rogdeck.keystore}
out=$(mktemp -d); mkdir "$out/cls"
[ -f "$KEY" ] || keytool -genkeypair -keystore "$KEY" -storepass rogdeck -keypass rogdeck -alias rogdeck -keyalg RSA -validity 10000 -dname CN=rogdeck
javac --release 8 -cp "$JAR" -d "$out/cls" src/io/github/terminator2424/rogdeck/*.java
dalvik-exchange --dex --output="$out/classes.dex" "$out/cls"
aapt package -f -M AndroidManifest.xml -S res -I "$JAR" --min-sdk-version 24 --target-sdk-version 29 --version-code 1 --version-name 0.1.0 -F "$out/raw.apk"
(cd "$out" && aapt add raw.apk classes.dex >/dev/null)
zipalign -f 4 "$out/raw.apk" "$out/aligned.apk"
apksigner sign --ks "$KEY" --ks-pass pass:rogdeck --out ../rogdeck.apk "$out/aligned.apk"
rm -rf "$out" ../rogdeck.apk.idsig
