pluginManagement {
    repositories {
        maven("https://maven-central.storage-download.googleapis.com/maven2") {
            name = "SerializationPluginCentralMirror"
            content {
                includeModule("org.jetbrains.kotlin.plugin.serialization", "org.jetbrains.kotlin.plugin.serialization.gradle.plugin")
                includeModule("org.jetbrains.kotlin", "kotlin-serialization")
            }
        }
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        maven("https://maven-central.storage-download.googleapis.com/maven2") {
            name = "SerializationRuntimeCentralMirror"
            content {
                includeModule("org.jetbrains.kotlin", "kotlin-serialization-compiler-plugin-embeddable")
                includeModuleByRegex("org[.]jetbrains[.]kotlinx", "kotlinx-serialization-(core|json)(-jvm)?")
            }
        }
        google()
        mavenCentral()
    }
}

rootProject.name = "LyricWave"
include(":app", ":host-netease")
include(":backdrop", ":glass")
include(":core", ":host-api", ":hook-runtime", ":host-applemusic", ":lyrics")
include(":plugin-api", ":plugin-runtime")
