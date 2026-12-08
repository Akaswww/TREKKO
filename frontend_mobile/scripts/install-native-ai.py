from pathlib import Path
p=Path('android/app/build.gradle')
s=p.read_text()
marker='// TREKKO native AI'
if marker not in s:
    p.with_suffix('.gradle.pre-ai').write_text(s)
    s+='\n'+marker+'''\nandroid {
    ndkVersion "28.2.13676358"
    defaultConfig {
        minSdkVersion 30
        ndk { abiFilters 'arm64-v8a' }
        externalNativeBuild { cmake { arguments '-DANDROID_STL=c++_static' } }
    }
    externalNativeBuild { cmake { path file('src/main/cpp/CMakeLists.txt'); version '3.22.1' } }
    packagingOptions { jniLibs { pickFirsts += ['**/libllama.so'] } }
}\n'''
    p.write_text(s)
