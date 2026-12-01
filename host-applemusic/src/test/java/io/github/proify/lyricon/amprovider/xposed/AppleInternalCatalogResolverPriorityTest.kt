package io.github.proify.lyricon.amprovider.xposed

import org.junit.Assert.assertEquals
import org.junit.Test

class AppleInternalCatalogResolverPriorityTest {
    @Test
    fun `concurrent reservation claims two unique slots and drains the remaining tasks in order`() {
        val queue = LockedIsrcFallbackQueue<Int>(2)
        repeat(20, queue::enqueue)
        val start = java.util.concurrent.CountDownLatch(1)
        val executor = java.util.concurrent.Executors.newFixedThreadPool(4)
        try {
            val futures = (0 until 8).map {
                executor.submit<Int?> {
                    start.await()
                    queue.reserve { AppleInternalCatalogResolver.RequestPriority.VISIBLE }
                }
            }
            start.countDown()
            val reserved = futures.mapNotNull { it.get(5, java.util.concurrent.TimeUnit.SECONDS) }
            assertEquals(listOf(0, 1), reserved.sorted())
            queue.complete()
            assertEquals(2, queue.reserve { AppleInternalCatalogResolver.RequestPriority.VISIBLE })
        } finally {
            executor.shutdownNow()
        }
    }

    @Test
    fun `fallback selector favors visible requests over FIFO order`() {
        assertEquals(
            1,
            AppleInternalCatalogResolver.selectNextRequestIndex(
                listOf(
                    AppleInternalCatalogResolver.RequestPriority.BACKGROUND,
                    AppleInternalCatalogResolver.RequestPriority.VISIBLE,
                    AppleInternalCatalogResolver.RequestPriority.ACTIVE_PAGE,
                ),
            ),
        )
    }

    @Test
    fun `fallback selector keeps FIFO order for equal priorities`() {
        assertEquals(
            0,
            AppleInternalCatalogResolver.selectNextRequestIndex(
                listOf(
                    AppleInternalCatalogResolver.RequestPriority.ACTIVE_PAGE,
                    AppleInternalCatalogResolver.RequestPriority.ACTIVE_PAGE,
                ),
            ),
        )
    }
}
