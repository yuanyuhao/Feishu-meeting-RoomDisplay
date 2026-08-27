package com.company.meetingroomdisplay

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import java.net.HttpURLConnection
import java.net.URL

class ScheduleRepository(
    private val serverUrl: String = BuildConfig.SERVER_URL,
) {
    private val json = Json { ignoreUnknownKeys = true }

    suspend fun fetchSchedule(roomId: String, deviceToken: String): RoomScheduleDto =
        request(
            path = "/api/v1/rooms/$roomId/schedule",
            headers = mapOf("X-Device-Token" to deviceToken),
        )

    suspend fun fetchImage(path: String): ByteArray = withContext(Dispatchers.IO) {
        val url = if (path.startsWith("http://") || path.startsWith("https://")) path else "${serverUrl.trimEnd('/')}/${path.trimStart('/')}"
        val connection = URL(url).openConnection() as HttpURLConnection
        try {
            connection.connectTimeout = 5_000
            connection.readTimeout = 10_000
            if (connection.responseCode !in 200..299) throw IllegalStateException("背景图片读取失败")
            connection.inputStream.use { it.readBytes() }
        } finally {
            connection.disconnect()
        }
    }

    suspend fun fetchRooms(adminPin: String): List<RoomInfoDto> =
        request(
            path = "/api/v1/admin/rooms",
            headers = mapOf("X-Admin-Pin" to adminPin),
        )

    suspend fun enrollDevice(
        adminPin: String,
        deviceId: String,
        deviceName: String,
        roomId: String,
    ): EnrollmentResultDto = request(
        path = "/api/v1/admin/devices/enroll",
        method = "POST",
        headers = mapOf("X-Admin-Pin" to adminPin),
        body = json.encodeToString(EnrollmentRequestDto(deviceId, deviceName, roomId)),
    )

    private suspend inline fun <reified T> request(
        path: String,
        method: String = "GET",
        headers: Map<String, String>,
        body: String? = null,
    ): T = withContext(Dispatchers.IO) {
        val connection = URL("${serverUrl.trimEnd('/')}$path").openConnection() as HttpURLConnection
        try {
            connection.requestMethod = method
            connection.connectTimeout = 5_000
            connection.readTimeout = 10_000
            connection.setRequestProperty("Accept", "application/json")
            headers.forEach(connection::setRequestProperty)
            if (body != null) {
                connection.doOutput = true
                connection.setRequestProperty("Content-Type", "application/json")
                connection.outputStream.bufferedWriter().use { it.write(body) }
            }
            if (connection.responseCode !in 200..299) {
                val detail = connection.errorStream?.bufferedReader()?.use { it.readText() }
                throw IllegalStateException(detail ?: "服务返回 ${connection.responseCode}")
            }
            connection.inputStream.bufferedReader().use { reader ->
                json.decodeFromString<T>(reader.readText())
            }
        } finally {
            connection.disconnect()
        }
    }
}
