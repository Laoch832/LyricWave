pluginManagement {
    repositories {
        maven("https://maven-central.storage-download.googleapis.com/maven2") {
            name = "KotlinPluginCentralMirror"
            content {
                includeGroupAndSubgroups("org.jetbrains.kotlin")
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
            name = "KotlinRuntimeCentralMirror"
            content {
                includeGroup("org.jetbrains.kotlin")
                includeGroup("org.jetbrains.kotlinx")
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
