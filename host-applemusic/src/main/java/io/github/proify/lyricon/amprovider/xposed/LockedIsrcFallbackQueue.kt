package io.github.proify.lyricon.amprovider.xposed

import io.github.proify.lyricon.amprovider.xposed.AppleInternalCatalogResolver.RequestPriority
import io.github.proify.lyricon.amprovider.xposed.AppleInternalCatalogResolver.Companion.selectNextRequestIndex

/** Reservation removes a pending task and claims a slot under the same lock. */
internal class LockedIsrcFallbackQueue<T>(private val capacity: Int) {
    private val pending = mutableListOf<T>()
    private var running = 0

    @Synchronized
    fun enqueue(task: T) {
        pending += task
    }

    @Synchronized
    fun reserve(priority: (T) -> RequestPriority): T? {
        if (running >= capacity) return null
        val index = selectNextRequestIndex(pending.map(priority)) ?: return null
        running++
        return pending.removeAt(index)
    }

    @Synchronized
    fun complete() {
        running = (running - 1).coerceAtLeast(0)
    }
}
