package com.company.meetingroomdisplay

import android.app.Application
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.os.Build
import android.provider.Settings
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch

data class DisplayUiState(
    val schedule: RoomScheduleDto? = null,
    val loading: Boolean = true,
    val offline: Boolean = false,
    val error: String? = null,
    val setupMode: Boolean = false,
    val rooms: List<RoomInfoDto> = emptyList(),
    val adminLoading: Boolean = false,
    val serverUrl: String = BuildConfig.SERVER_URL,
    val backgroundBitmap: Bitmap? = null,
    val backgroundUrl: String? = null,
)

class DisplayViewModel(application: Application) : AndroidViewModel(application) {
    private val preferences = application.getSharedPreferences("device_binding", 0)
    private var serverUrl: String = preferences.getString("server_url", BuildConfig.SERVER_URL) ?: BuildConfig.SERVER_URL
    private var repository = ScheduleRepository(serverUrl)
    private val _state = MutableStateFlow(DisplayUiState())
    val state: StateFlow<DisplayUiState> = _state.asStateFlow()

    private var roomId: String? = preferences.getString("room_id", null)
    private var deviceToken: String? = preferences.getString("device_token", null)

    init {
        if (roomId == null || deviceToken == null) {
            _state.value = DisplayUiState(loading = false, setupMode = true, serverUrl = serverUrl)
        }
        viewModelScope.launch {
            while (isActive) {
                if (!_state.value.setupMode) refresh()
                delay(30_000)
            }
        }
    }

    fun enterAdmin() {
        _state.value = _state.value.copy(setupMode = true, rooms = emptyList(), error = null, serverUrl = serverUrl)
    }

    fun exitAdmin() {
        if (roomId != null && deviceToken != null) {
            _state.value = _state.value.copy(setupMode = false, rooms = emptyList(), error = null)
            viewModelScope.launch { refresh() }
        }
    }

    fun loadRooms(adminPin: String, requestedServerUrl: String) {
        if (adminPin.isBlank()) {
            _state.value = _state.value.copy(error = "请输入管理员 PIN")
            return
        }
        val normalizedUrl = requestedServerUrl.trim().trimEnd('/')
        if (!normalizedUrl.startsWith("http://") && !normalizedUrl.startsWith("https://")) {
            _state.value = _state.value.copy(error = "服务地址必须以 http:// 或 https:// 开头")
            return
        }
        viewModelScope.launch {
            _state.value = _state.value.copy(adminLoading = true, error = null)
            val candidateRepository = ScheduleRepository(normalizedUrl)
            runCatching { candidateRepository.fetchRooms(adminPin) }
                .onSuccess { rooms ->
                    serverUrl = normalizedUrl
                    repository = candidateRepository
                    _state.value = _state.value.copy(rooms = rooms, adminLoading = false, serverUrl = normalizedUrl)
                }
                .onFailure { error -> _state.value = _state.value.copy(adminLoading = false, error = readable(error)) }
        }
    }

    fun bindRoom(adminPin: String, room: RoomInfoDto) {
        viewModelScope.launch {
            _state.value = _state.value.copy(adminLoading = true, error = null)
            val context = getApplication<Application>()
            val deviceId = Settings.Secure.getString(context.contentResolver, Settings.Secure.ANDROID_ID)
            runCatching {
                repository.enrollDevice(adminPin, deviceId, Build.MODEL ?: "Android display", room.roomId)
            }.onSuccess { result ->
                roomId = result.room.roomId
                deviceToken = result.deviceToken
                preferences.edit()
                    .putString("server_url", serverUrl)
                    .putString("room_id", roomId)
                    .putString("device_token", deviceToken)
                    .apply()
                _state.value = DisplayUiState(loading = true)
                refresh()
            }.onFailure { error ->
                _state.value = _state.value.copy(adminLoading = false, error = readable(error))
            }
        }
    }

    private suspend fun refresh() {
        val selectedRoom = roomId ?: return
        val token = deviceToken ?: return
        runCatching { repository.fetchSchedule(selectedRoom, token) }
            .onSuccess { schedule ->
                val imageUrl = schedule.displayConfig.backgroundImageUrl
                val oldState = _state.value
                val bitmap = when {
                    imageUrl == null -> null
                    imageUrl == oldState.backgroundUrl -> oldState.backgroundBitmap
                    else -> runCatching {
                        val bytes = repository.fetchImage(imageUrl)
                        BitmapFactory.decodeByteArray(bytes, 0, bytes.size)
                    }.getOrNull()
                }
                _state.value = DisplayUiState(
                    schedule = schedule,
                    loading = false,
                    backgroundBitmap = bitmap,
                    backgroundUrl = imageUrl,
                )
            }
            .onFailure { error ->
                _state.value = _state.value.copy(
                    loading = false,
                    offline = _state.value.schedule != null,
                    error = readable(error),
                )
            }
    }

    private fun readable(error: Throwable): String = when {
        error.message?.contains("401") == true -> "管理员 PIN 或设备凭证无效"
        else -> error.message ?: "无法连接服务器"
    }
}
