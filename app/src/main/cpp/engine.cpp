#include <jni.h>

#include <string>

extern "C" JNIEXPORT jstring JNICALL
Java_com_stahij_pr2_MainActivity_nativeEngineStatus(JNIEnv* env, jobject /* instance */) {
    constexpr char kStatus[] =
        "Native C++ engine loaded successfully. Renderer and game systems are not implemented yet.";
    return env->NewStringUTF(kStatus);
}
