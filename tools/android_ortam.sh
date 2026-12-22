#!/bin/sh
# Derleme ortamı (yeni Claude oturumu / temiz Linux): Android SDK + NDK + libv2ray.aar. ~15–20 dk, tekrar çalıştırılabilir.
#   cd vpn && sh tools/android_ortam.sh
# Sonra imza + SUB_URL: docs/devir.md «Derleme». libv2ray.aar depoda yok (android/app/libs gitignore'da).
set -e
cd "$(dirname "$0")/.."
R=$(pwd)
export ANDROID_HOME=${ANDROID_HOME:-/opt/android-sdk}
NDK=27.2.12479018
XL=v0.0.0-20261110063532-b5a377087e74   # github.com/2dust/androidlibxraylite — programdaki Xray bu sürümden
AAR=${AAR:-$R/android/app/libs/libv2ray.aar}
command -v go >/dev/null || { echo "Go yok (go1.22+ gerek)"; exit 1; }
if [ ! -x $ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager ]; then
  mkdir -p $ANDROID_HOME/cmdline-tools && cd /tmp
  curl -fsSL -o clt.zip https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip
  rm -rf $ANDROID_HOME/cmdline-tools/cmdline-tools && unzip -q clt.zip -d $ANDROID_HOME/cmdline-tools
  mv $ANDROID_HOME/cmdline-tools/cmdline-tools $ANDROID_HOME/cmdline-tools/latest
fi
yes | $ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager --licenses >/dev/null 2>&1 || true
$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager "platforms;android-35" "build-tools;35.0.0" "platform-tools" "cmake;3.22.1" "ndk;$NDK" >/tmp/sdkm.log 2>&1
echo "sdk.dir=$ANDROID_HOME" > $R/android/local.properties
echo "✅ SDK: $ANDROID_HOME"
if [ ! -s "$AAR" ]; then
  export PATH=$PATH:$(go env GOPATH)/bin ANDROID_NDK_HOME=$ANDROID_HOME/ndk/$NDK
  command -v gomobile >/dev/null || { go install golang.org/x/mobile/cmd/gomobile@latest && go install golang.org/x/mobile/cmd/gobind@latest; }
  gomobile init
  D=$(cd /tmp && go mod download -json github.com/2dust/androidlibxraylite@$XL | python3 -c "import json,sys;print(json.load(sys.stdin)['Dir'])")
  rm -rf /tmp/axl && cp -r "$D" /tmp/axl && chmod -R u+w /tmp/axl && cd /tmp/axl
  go get golang.org/x/mobile/bind@latest || true
  # -checklinkname=0 olmazsa: «invalid reference to net.zoneCache»
  gomobile bind -androidapi 21 -ldflags='-s -w -checklinkname=0' -trimpath -o /tmp/libv2ray.aar ./ >/tmp/gomobile.log 2>&1 || { tail -20 /tmp/gomobile.log; exit 1; }
  zip -q -d /tmp/libv2ray.aar 'jni/x86/*' 'jni/x86_64/*' || true   # sadece arm (APK ~30 MB)
  mkdir -p "$(dirname "$AAR")" && cp /tmp/libv2ray.aar "$AAR"
fi
ls -la "$AAR" && echo "✅ libv2ray.aar"
