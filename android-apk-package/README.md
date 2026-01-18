# Constitutional Rights App - Android APK Build Guide

This package contains everything you need to build the Constitutional Rights Android APK.

## Prerequisites

### 1. Install Android Studio
Download and install Android Studio from: https://developer.android.com/studio

### 2. Install Java JDK 17+
Download from: https://adoptium.net/ or https://www.oracle.com/java/technologies/downloads/

### 3. Set Environment Variables (Windows)
```cmd
setx ANDROID_HOME "C:\Users\<username>\AppData\Local\Android\Sdk"
setx JAVA_HOME "C:\Program Files\Eclipse Adoptium\jdk-17.0.x"
```

### For Mac/Linux:
```bash
export ANDROID_HOME=$HOME/Library/Android/sdk  # Mac
export ANDROID_HOME=$HOME/Android/Sdk          # Linux
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk  # Linux
```

## Quick Build Instructions

### Option 1: Using Android Studio (Recommended)

1. Open Android Studio
2. Click **File > Open**
3. Navigate to the `frontend/android` folder in this package
4. Wait for Gradle sync to complete
5. Click **Build > Build Bundle(s) / APK(s) > Build APK(s)**
6. Find your APK at: `android/app/build/outputs/apk/debug/app-debug.apk`

### Option 2: Using Command Line

```bash
cd frontend/android

# For Debug APK
./gradlew assembleDebug

# For Release APK (requires signing)
./gradlew assembleRelease
```

## APK Output Locations

- **Debug APK**: `frontend/android/app/build/outputs/apk/debug/app-debug.apk`
- **Release APK**: `frontend/android/app/build/outputs/apk/release/app-release.apk`

## Creating a Signed Release APK

1. Generate a keystore:
```bash
keytool -genkey -v -keystore my-release-key.keystore -alias constitutional-rights -keyalg RSA -keysize 2048 -validity 10000
```

2. Create `frontend/android/keystore.properties`:
```properties
storePassword=your_store_password
keyPassword=your_key_password
keyAlias=constitutional-rights
storeFile=path/to/my-release-key.keystore
```

3. Build signed APK:
```bash
cd frontend/android
./gradlew assembleRelease
```

## App Details

- **App Name**: Constitutional Rights
- **Package ID**: com.constitutionalrights.app
- **Min SDK**: 22 (Android 5.1+)
- **Target SDK**: 33 (Android 13)

## Features

- All 27 Constitutional Amendments
- In-depth First & Fourth Amendment coverage
- Landmark case law with external links
- Know Your Rights practical guides
- Search functionality
- Professional legal styling

## Troubleshooting

### Gradle Sync Failed
- Ensure Android SDK is installed
- Check ANDROID_HOME environment variable
- Try "File > Invalidate Caches and Restart" in Android Studio

### Build Failed
- Run `./gradlew clean` then rebuild
- Check Java version (JDK 17+ required)
- Ensure all SDK components are installed

### App Shows Blank Screen
- The app requires internet to load initial data
- Check if the backend server is running
- For offline use, consider bundling the data

## Publishing to Google Play Store

1. Create a Google Play Developer account ($25 one-time fee)
2. Generate a signed release APK or App Bundle
3. Create your app listing with screenshots and descriptions
4. Upload the APK/Bundle and submit for review

## Support

For issues or questions, please refer to:
- Capacitor Docs: https://capacitorjs.com/docs
- Android Studio Guide: https://developer.android.com/studio/build
